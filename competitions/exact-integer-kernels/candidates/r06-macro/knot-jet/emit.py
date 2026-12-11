"""C11 and LLVM companion exp paths share the same operation graph."""

import json
from pathlib import Path
import struct

from design import GUARD, HERE, HI, LO, N, Q, SIGN, save, sha


def ancestor(tag):
    # Use only the generic emission routines, not the old numerical algorithm.
    src=HERE.parent/"square-chain/emit.py"
    b=src.read_bytes()
    assert sha(b)=="2c1437d5a654525bfe6c90b209aa579951b5cf866cefcbad341751e5a0742406"
    s=b.decode("ascii")
    d={}
    exec(compile(s[s.index("OPS = "):s.index("\ndef render")],str(src),"exec"),d)
    return d[tag]


class Emit(ancestor("Emitter")):
    def extended(self,verb,x,y,fmt=None):
        t=f"v{self.n}"
        self.n+=1
        if self.ir:
            self.out.append(f"    %{t} = {verb} i32 {self.r(x)}, {self.r(y)}")
        else:
            self.out.append(f"    uint32_t {t} = "+fmt.format(self.r(x),self.r(y))+";")
        return t

    def asr(self,x,s):
        return self.extended("ashr",x,s,"((({0} ^ 0x80000000u) >> {1}) - (0x80000000u >> {1}))")

    def lt_as_int(self,x,y):
        b=self.op("ult",x,y)
        if not self.ir:
            return b
        t=f"v{self.n}"
        self.n+=1
        self.out.append(f"    %{t} = zext i1 %{b} to i32")
        return t

    def at(self,x):
        t=f"v{self.n}"
        self.n+=1
        if self.ir:
            self.out.extend([f"    %{t}p = getelementptr inbounds [513 x i32], ptr @bank, i32 0, i32 %{x}",
                             f"    %{t} = load i32, ptr %{t}p, align 4"])
        else:
            self.out.append(f"    uint32_t {t} = bank[{x}];")
        return t


def render(lang,mode):
    # gift() removes the whole warp but still pays real table, decode, blend,
    # RNE guard, and dispatch. Its second argument must be the exact integer
    # Q25 weight for the same word from the full graph below, not just in range.
    q=Emit(lang,"kj_"+mode,("w","weight") if mode=="gift" else ("w",))
    p=q.op
    mag=p("and","w",SIGN-1)
    q.guard(p("ult",p("sub",mag,LO),HI-LO),"decode")
    m=p("or",p("and",mag,0x7fffff),1<<23)
    es=p("sub",p("lshr",mag,23),122)
    x=p("shl",m,es)
    s=p("sub",0,p("lshr","w",31))
    pos=p("add",p("sub",p("xor",x,s),s),SIGN)
    j=p("lshr",pos,23)
    a,b=q.at(j),q.at(p("add",j,1))
    e=p("lshr",a,27)
    q.guard(p("ult",p("xor",a,b),Q),"same_binade")
    if mode=="gift":
        weight="weight"
    else:
        r=p("and",pos,N-1)
        v=p("lshr",p("add",r,32),6)
        z=p("sub",v,65536)
        sq=p("mul",z,z)
        good=q.lt_as_int(p("sub",v,1),131071)
        a0=p("and",p("lshr",p("xor",sq,0xffffffff),15),p("sub",0,good))
        c=q.asr(p("mul",p("mul",p("lshr",a0,6),q.asr(z,5)),683),22)
        weight=p("sub",p("shl",r,2),p("add",a0,c))

    # Exact unsigned 24x25 product shifted 25. Partial sizes are 13 and
    # 12 bits here, not the generic 16x16 full-high-word routine.
    d=p("sub",b,a)
    dh,dl=p("lshr",d,13),p("and",d,8191)
    wh,wl=p("lshr",weight,12),p("and",weight,4095)
    cross=p("add",p("shl",p("mul",dh,wl),1),p("mul",dl,wh))
    blend=p("add",p("mul",dh,wh),
            p("lshr",p("add",cross,p("lshr",p("mul",dl,wl),12)),13))
    z=p("add",p("add",p("and",a,Q-1),blend),8)
    if mode!="unchecked":
        q.guard(p("ult",p("and",p("sub",z,GUARD),15),16-2*GUARD),"commit")
    q.ret(p("add",p("shl",p("add",e,111),23),p("lshr",z,4)))
    return q.end(True)


def main():
    b=(HERE/"knots.u32le").read_bytes()
    proof=(HERE/"design.json").read_bytes()
    assert sha(b)==json.loads(proof)["binary_sha256"]
    a=struct.unpack("<513I",b[:2052])
    c=("/* Diagnostic integer C11: zero is a decline, not a result. */\n"
       "static const uint32_t bank[513] = {\n")
    for i in range(0,len(a),8):
        c+="    "+", ".join(f"0x{k:08x}u" for k in a[i:i+8])+",\n"
    c+="};\n\n"+"\n".join(render("c",m) for m in ("exp","gift","unchecked"))
    ir="@bank = internal constant [513 x i32] ["+",\n".join(f"i32 {k}" for k in a)
    ir+='], section ".rodata", align 4\n\n'+"\n".join(render("ir",m) for m in ("exp","gift"))
    c,ir=c.encode("ascii"),ir.encode("ascii")
    (HERE/"probe.c").write_bytes(c)
    (HERE/"probe.ll").write_bytes(ir)
    save("emit.json",{"emitter_sha256":sha(Path(__file__).read_bytes()),"design_sha256":sha(proof),
                      "c_sha256":sha(c),"ir_sha256":sha(ir)})


if __name__=="__main__":
    main()
