"""Generate C11 and companion LLVM IR from the same 32-bit operation graph."""

from pathlib import Path

from design import ERR, HERE, INV, LO, LOG, SPAN, prove, save, sha

OPS = {
    "add":"+","sub":"-","mul":"*","lshr":">>","shl":"<<",
    "and":"&","or":"|","xor":"^","ult":"<","uge":">=",
}


class Emitter:
    def __init__(self, language, symbol, arguments):
        self.ir = language=="ir"
        self.n=0
        self.out=[]
        if self.ir:
            self.out.append("define dso_local i32 @"+symbol+"("+
                            ", ".join("i32 %"+a for a in arguments)+") nounwind {")
            self.begin("entry")
        else:
            self.out.append("uint32_t "+symbol+"("+
                            ", ".join("uint32_t "+a for a in arguments)+")\n{")

    def r(self,x):
        if isinstance(x,int):
            assert 0<=x<1<<32
            return str(x)+("" if self.ir else "u")
        return ("%"+x) if self.ir else x

    def op(self,k,a,b):
        i=self.n
        self.n+=1
        x,y=self.r(a),self.r(b)
        t=f"v{i}"
        if self.ir:
            cmd=("icmp "+k if k in ("ult","uge") else k)
            s=f"%{t} = {cmd} i32 {x}, {y}"
        else:
            s=f"uint32_t {t} = {x} {OPS[k]} {y};"
        self.out.append("    "+s)
        return t

    def begin(self,name):
        if self.ir:
            self.out.append(name+":")

    def guard(self, condition, advance):
        if self.ir:
            self.out.append(f"    br i1 {self.r(condition)}, label %{advance}, label %decline")
            self.begin(advance)
        else:
            self.out.append(f"    if (!{self.r(condition)}) return 0u;")

    def ret(self,v):
        self.out.append(("    ret i32 " if self.ir else "    return ")+self.r(v)+("" if self.ir else ";"))

    def end(self, declines):
        if self.ir and declines:
            self.begin("decline")
            self.ret(0)
        self.out.append("}\n")
        return "\n".join(self.out)


def render(lang, constants, mode):
    # Stage diagnostics use the real reduction and same point operation graph.
    # reduced() deliberately gifts the reduced Q31 word; only used on its domain.
    functions={"exp":("w",),"unchecked":("w",),"phase":("w",),"value":("w",),"reduced":("r",)}
    q=Emitter(lang,"sq3_"+mode,functions[mode])
    p=q.op

    def mask(x):
        return p("sub",0,p("lshr",x,31))

    def neg(x,m):
        return p("sub",p("xor",x,m),m)

    def square(x):
        h,l=p("lshr",x,15),p("and",x,32767)
        return p("lshr",p("add",p("mul",h,h),p("lshr",p("mul",h,l),14)),1)

    def times(x,key):
        c=constants[key]
        h,l=p("lshr",x,15),p("and",x,32767)
        a=p("mul",h,c>>15)
        b=p("mul",h,c&32767)
        d=p("mul",l,c>>15)
        return p("lshr",p("add",a,p("lshr",p("add",b,d),15)),1)

    if mode!="reduced":
        mag=p("and","w",0x7fffffff)
        q.guard(p("ult",p("sub",mag,LO),SPAN),"body")
        m=p("or",p("and",mag,0x7fffff),1<<23)
        es=p("sub",p("lshr",mag,23),119)
        x16=p("lshr",m,p("sub",15,es))
        n=p("lshr",p("add",p("mul",x16,INV),1<<27),28)
        wmask=mask("w")
        r=neg(p("sub",p("shl",m,es),p("mul",n,LOG)),wmask)
        if mode=="phase":
            q.ret(r)
            return q.end(True)
    else:
        r="r"
    rmask=mask(r)
    ar=neg(r,rmask)
    z=square(ar)
    z4=square(z)
    w=p("add",r,p("add",times(z,"U"),times(z4,"V")))
    k=square(neg(w,rmask))
    delta=p("lshr",p("mul",p("lshr",ar,5),constants["L"]),26)
    small=neg(p("add",times(neg(p("sub",k,z),rmask),"H"),delta),rmask)
    point=p("add",p("add",1<<31,r),p("add",p("add",p("lshr",k,1),times(z4,"J")),small))
    if mode in ("reduced","value"):
        q.ret(point)
        return q.end(mode!="reduced")

    s=p("add",7,p("lshr",point,31))
    half=p("shl",1,p("sub",s,1))
    t=p("add",point,half)
    if mode=="exp":
        step=p("shl",1,s)
        phase=p("and",p("sub",t,ERR),p("sub",step,1))
        q.guard(p("ult",phase,p("sub",step,2*ERR)),"pack")
    base=p("shl",p("add",127,neg(n,wmask)),23)
    q.ret(p("add",p("sub",base,p("shl",1,p("sub",31,s))),p("lshr",t,s)))
    return q.end(True)


def main():
    p=prove()
    save("design.json",p)
    cs=p["fixed_q31_constants"]
    c=("/* C11 diagnostics. 0 from sq3_exp is a decline, not an answer. */\n"+
       "\n".join(render("c",cs,m) for m in ("exp","unchecked","phase","value","reduced"))).encode("ascii")
    ir="\n".join(render("ir",cs,m) for m in ("exp","reduced")).encode("ascii")
    (HERE/"probe.c").write_bytes(c)
    (HERE/"probe.ll").write_bytes(ir)
    save("emit.json",{"driver_sha256":sha(Path(__file__).read_bytes()),
                      "design_sha256":sha((HERE/"design.json").read_bytes()),
                      "c_sha256":sha(c),"ir_sha256":sha(ir)})


if __name__=="__main__":
    main()
