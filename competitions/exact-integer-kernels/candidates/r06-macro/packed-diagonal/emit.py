"""C11 and companion IR for isolation diagnostics, not a warp producer."""
import json

from common import HERE,SHA,B,BASES,N
from screen import load


class Code:
    sym={"add":"+","sub":"-","and":"&","or":"|","mul":"*","lshr":">>","shl":"<<",
         "ult":"<","uge":">="}

    def __init__(self,n,args):
        self.c=[f"uint32_t {n}("+", ".join("uint32_t "+a for a in args)+")","{"]
        self.rv=[f"define dso_local i32 @{n}("+", ".join("i32 %"+a for a in args)+") {","entry:"]
        self.arm=self.rv.copy()
        self.outside=False

    def f(self,n,op,a,b=None,all_targets=True):
        cv=lambda x:f"{x}u" if isinstance(x,int) else x
        iv=lambda x:str(x) if isinstance(x,int) else "%"+x
        if op=="bit":
            self.c.append(f"    uint32_t {n} = {a};")
            row=f"  %{n} = zext i1 %{a} to i32"
        else:
            self.c.append(f"    uint32_t {n} = {cv(a)} {self.sym[op]} {cv(b)};")
            op="icmp "+op if op in ("ult","uge") else op
            row=f"  %{n} = {op} i32 {iv(a)}, {iv(b)}"
        if all_targets:
            self.rv.append(row)
        self.arm.append(row)
        return n

    def guard(self,test):
        self.outside=True
        self.c.append(f"    if ({test}) return 0u;")
        for l in (self.rv,self.arm):
            l.extend((f"  br i1 %{test}, label %out, label %body","body:"))

    def split_product(self,x,y):
        def f(n,o,a,b):
            return self.f(n,o,a,b,False)
        a=f("a","and",x,65535)
        b=f("b","and",y,65535)
        aa=f("aa","lshr",x,16)
        bb=f("bb","lshr",y,16)
        p=f("p","mul",a,b)
        ph=f("ph","lshr",p,16)
        q=f("q","mul",aa,b)
        q=f("t1","add",q,ph)
        l1=f("l1","and",q,65535)
        qh=f("qh","lshr",q,16)
        tt=f("tt","mul",a,bb)
        tt=f("t2","add",tt,l1)
        th=f("th","lshr",tt,16)
        pl=f("pl","and",p,65535)
        dz=f("zlo","shl",tt,16)
        lo=f("lo","or",dz,pl)
        hh=f("hh","mul",aa,bb)
        hh=f("h1","add",hh,qh)
        hi=f("hi","add",hh,th)
        def iv(v):return str(v) if isinstance(v,int) else "%"+v
        self.rv += [f"  %x64 = zext i32 {iv(x)} to i64",f"  %y64 = zext i32 {iv(y)} to i64",
                    "  %p64 = mul i64 %x64, %y64","  %lo = trunc i64 %p64 to i32",
                    "  %upper = lshr i64 %p64, 32","  %hi = trunc i64 %upper to i32"]
        return lo,hi

    def finish(self,x):
        self.c.extend((f"    return {x};","}"))
        for l in (self.rv,self.arm):
            l.append(f"  ret i32 %{x}")
            if self.outside:
                l.extend(("out:","  ret i32 0"))
            l.append("}")
        return ["\n".join(text)+"\n" for text in (self.c,self.rv,self.arm)]


def make_fn(mode,y0):
    sym={"low":"ordinary17","only":"negacyclic17","constant":"gift_constant_exp","dynamic":"gift_row_exp"}
    args={"low":("x","y"),"only":("x","y"),"constant":("w","v"),"dynamic":("w","v","y")}[mode]
    g=Code(sym[mode],args)
    f=g.f
    if mode=="low":
        p=f("p","mul","x","y")
        return g.finish(f("word","lshr",p,15))
    if mode in ("constant","dynamic"):
        r=f("r","sub","w",BASES[0])
        g.guard(f("range_bad","uge",r,N))
        v=f("packed_v","shl","v",17)
        x=f("x","or",r,v)
    else:
        x="x"
    y=3*B+1 if mode=="constant" else "y"
    lo,hi=g.split_product(x,y)
    h=f("high_fold","lshr",hi,2)
    v=f("biased","add",lo,B//2)
    c=f("carry_pred","ult",v,lo)
    c=f("carry","bit",c)
    b=f("borrow_pred","ult",v,h)
    b=f("borrow","bit",b)
    l=f("cent_low","sub",v,h)
    z=f("cent_hi0","add",hi,c)
    z=f("cent_hi1","sub",z,b)
    z=f("cent_hi","and",z,3)
    hl=f("hi_lane","shl",z,15)
    ll=f("lo_lane","lshr",l,17)
    r=f("diag","or",hl,ll)
    if mode in ("constant","dynamic"):
        r=f("answer","sub",y0,r)
    return g.finish(r)


def main():
    d,_,sha=load()
    y=int(d["anchoring_raw_output_words"][0],16)
    c,rv,arm=["#include <stdint.h>\n"],[],[]
    for mode in ("low","only","constant","dynamic"):
        a,b,d=make_fn(mode,y)
        c.append(a);rv.append(b);arm.append(d)
    out={}
    for mode,lst in (("probe.c",c),("probe-rv32im.ll",rv),("probe-thumbv6m.ll",arm)):
        raw="\n".join(lst).encode("ascii")
        (HERE/mode).write_bytes(raw)
        out[mode]=SHA(raw)
    (HERE/"emit.json").write_bytes((json.dumps({"screen_sha256":sha,"generated_sha256":out,
                        "source_sha256":SHA((HERE/"emit.py").read_bytes())},indent=2)+"\n").encode("ascii"))


if __name__=="__main__":
    main()
