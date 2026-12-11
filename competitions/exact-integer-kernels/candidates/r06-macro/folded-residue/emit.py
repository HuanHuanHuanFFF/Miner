"""Both complete probes share the same input, table, precision, and guard."""

import json
from pathlib import Path

from design import B, ERR, HERE, MAG_HI, MAG_LO, MASK, N, Q, SCALE, proof, save, sha


def load_emitter():
    root=HERE.parent/"square-chain"
    # The emitter has a plain 'design' import already resolved to this route.
    # Load its generic class without the numerical route imports.
    buf=(root/"emit.py").read_bytes()
    assert sha(buf)=="2c1437d5a654525bfe6c90b209aa579951b5cf866cefcbad341751e5a0742406"
    source=buf.decode("ascii")
    p=source.index("OPS = ")
    q=source.index("\ndef render")
    s={}
    exec(compile(source[p:q],str(root/"emit.py"),"exec"),s)
    return s["Emitter"]


class Emit(load_emitter()):
    def table(self,index,i):
        p=self.op("add",index,i)
        v=f"v{self.n}"
        self.n+=1
        if self.ir:
            self.out.extend([f"    %{v}p = getelementptr inbounds [{6*N} x i32], ptr @bank, i32 0, i32 %{p}",
                             f"    %{v} = load i32, ptr %{v}p, align 4"])
        else:
            self.out.append(f"    uint32_t {v} = bank[{p}];")
        return v

    def carry(self,a,b):
        p=self.op("ult",a,b)
        if not self.ir:
            return p
        v=f"v{self.n}"
        self.n+=1
        self.out.append(f"    %{v} = zext i1 %{p} to i32")
        return v


def render(lang,mode):
    q=Emit(lang,"fr_"+mode,("w",))
    p=q.op

    def mask(x):
        return p("sub",0,p("lshr",x,31))

    def sign(x,m):
        return p("sub",p("xor",x,m),m)

    def fold(x):
        return p("add",p("lshr",x,16),p("and",x,MASK))

    mag=p("and","w",0x7fffffff)
    q.guard(p("ult",p("sub",mag,MAG_LO),MAG_HI-MAG_LO),"select_row")
    m=p("or",p("and",mag,0x7fffff),1<<23)
    es=p("sub",p("lshr",mag,23),122)
    X=p("shl",m,es)
    signed_half=p("lshr","w",31)
    row=p("sub",p("lshr",X,23),1)
    ix=p("mul",p("add",row,p("mul",signed_half,N)),3)
    base=q.table(ix,0)
    q.guard(p("ult",0,base),"compute")
    M=q.table(ix,1)
    packet=q.table(ix,2)

    r=sign(p("sub",p("and",X,(1<<23)-1),1<<22),p("sub",0,signed_half))
    rmask=mask(r)
    ar=sign(r,rmask)
    h,l=p("lshr",ar,13),p("and",ar,8191)
    quad=p("add",p("mul",h,h),p("lshr",p("mul",h,l),12))
    c0=p("lshr",p("mul",p("lshr",quad,5),p("lshr",ar,9)),9)
    cb=p("lshr",p("mul",c0,21845),21)
    T=p("add",p("add",p("add",1<<25,p("shl",r,3)),quad),sign(cb,rmask))
    a,u=p("lshr",M,20),p("and",M,SCALE-1)
    main=p("mul",a,T)
    off=p("add",p("shl",p("and",main,2047),20),p("shl",p("and",packet,255),23))
    carrier=p("add",base,p("lshr",main,11))

    if mode in ("crt","unchecked"):
        low=p("add",p("mul",u,T),off)
        # Both addends are owned; canonical residues need not distinguish 0
        # and 65535. The product+folded offset fits in one uint32_t.
        v=p("add",p("mul",p("lshr",packet,8),fold(fold(T))),fold(off))
        d=p("sub",fold(v),fold(low))
        lift=p("lshr",p("add",d,2*B+3),16)
        rank=p("and",p("or",p("shl",p("add",d,lift),1),p("lshr",low,31)),MASK)
        answer=p("add",p("sub",carrier,4),rank)
    else:
        assert mode=="split"
        uh,ul=p("lshr",u,16),p("and",u,MASK)
        th,tl=p("lshr",T,16),p("and",T,MASK)
        lo0=p("mul",ul,tl)
        cross=p("add",p("mul",uh,tl),p("mul",ul,th))
        lo1=p("add",lo0,p("shl",cross,16))
        low=p("add",lo1,off)
        hi=p("add",p("add",p("mul",uh,th),p("lshr",cross,16)),
             p("add",q.carry(lo1,lo0),q.carry(low,lo1)))
        answer=p("add",carrier,p("or",p("shl",hi,1),p("lshr",low,31)))
    if mode!="unchecked":
        q.guard(p("ult",p("and",p("sub",low,ERR),Q-1),Q-2*ERR),"commit")
    q.ret(answer)
    return q.end(True)


def main():
    d=(HERE/"design.json").read_bytes()
    a=json.loads(d)
    assert a["driver_sha256"]==sha((HERE/"design.py").read_bytes())
    assert a["proof"]==proof()
    vals=[v for row in a["bank"] for v in row]
    assert len(vals)==6*N
    C="/* Diagnostic C11; 0 means decline, not correct on all inputs. */\n"
    C+=f"static const uint32_t bank[{len(vals)}] = {{\n"
    for i in range(0,len(vals),9):
        C+="    "+", ".join(f"{v}u" for v in vals[i:i+9])+",\n"
    C+="};\n\n"
    C+="\n".join(render("c",m) for m in ("crt","split","unchecked"))
    I=f"@bank = internal constant [{len(vals)} x i32] ["
    I+=",\n".join(f"i32 {v}" for v in vals)
    I+='], section ".rodata", align 4\n\n'
    I+="\n".join(render("ir",m) for m in ("crt","split"))
    u,v=C.encode("ascii"),I.encode("ascii")
    (HERE/"probe.c").write_bytes(u)
    (HERE/"probe.ll").write_bytes(v)
    save("emit.json",{"driver_sha256":sha(Path(__file__).read_bytes()),"design_sha256":sha(d),
                     "generic_emitter_sha256":sha((HERE.parent/"square-chain/emit.py").read_bytes()),
                     "c_sha256":sha(u),"ir_sha256":sha(v)})


if __name__=="__main__":
    main()
