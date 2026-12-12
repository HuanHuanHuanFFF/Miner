"""RV signed high products and byte-exact Thumb decompositions on one packed bank."""
from collections import Counter,defaultdict
import gzip
import json
import struct
from synth import HERE,LO,M,S,FN,K,ARCH,sha,digest,save,helper


def ir(a,bank):
    vals=", ".join(f"i32 {v}" for v, in struct.iter_unpack("<I",bank))
    lines=[f"@bank = internal constant [1920 x i32] [{vals}], align 4"]
    def put(s):
        reg="%q"+str(len(lines))
        lines.append(f"  {reg} = {s}")
        return reg
    def op(code,x,y):
        return put(f"{code} i32 {x}, {y}")
    add=lambda x,y:op("add",x,y)
    mul=lambda x,y:op("mul",x,y)
    ls=lambda x,y:op("shl",x,y)
    sr=lambda x,y:op("lshr",x,y)
    ar=lambda x,y:op("ashr",x,y)
    mask=lambda x,y:op("and",x,y)
    def high(x,y):
        l,r=[put(f"sext i32 {b} to i64") for b in (x,y)]
        p=put(f"mul i64 {l}, {r}")
        h=put(f"lshr i64 {p}, 32")
        return put(f"trunc i64 {h} to i32")
    def short(x,y,r):
        p=mul(x,ar(y,18))
        q=mul(x,mask(sr(y,4),16383))
        t=mul(x,mask(y,15))
        return ar(add(p,ar(add(q,ar(t,4)),14)),r-18)
    for f,name in enumerate(FN):
        lines.extend([f"define dso_local i32 @{name}_p(i32 %w) nounwind {{","entry:"])
        j=sr(op("sub","%w",LO),18)
        i=mask(j,8191)
        ok=op("icmp ult",i,128)
        lines.extend([f"  br i1 {ok}, label %work, label %out","work:"])
        g=4 if f==2 else add(2*f,sr(j,13))
        ix=mul(add(ls(g,7),i),3)
        r=put(f"getelementptr inbounds i32, ptr @bank, i32 {ix}")
        def load(j):
            p=put(f"getelementptr inbounds i32, ptr {r}, i32 {j}")
            return put(f"load i32, ptr {p}, align 4")
        P,A,B=map(load,range(3))
        t=ls("%w",14)
        k=ls(B,19)
        if a=="rv32im":
            v=add(B,high(ar(t,6),k))
            u=add(A,high(ar(t,10),v))
            p=add(P,high(t,u))
        else:
            x=ar(t,14)
            v=add(B,ar(mul(x,ar(k,19)),5))
            u=add(A,short(x,v,28))
            p=add(P,short(x,u,18))
        good=op("icmp ne",mask(p,28<<f),0)
        lines.extend([f"  br i1 {good}, label %accept, label %reject","accept:"])
        base=op("or",K[f],mask("%w",S)) if f==2 else K[f]
        y=add(base,sr(p,5+f))
        lines.extend([f"  ret i32 {y}","reject:","  ret i32 1","out:","  ret i32 0","}"])
    return "\n".join(lines)+"\n"


def run():
    h,isa,pins=helper().prior().base().helper("fused-coordinate/target.py").binding()
    doc=json.loads((HERE/"host.json").read_bytes())
    assert doc["driver"]==sha("host.py") and doc["core"]==sha("core.c") and doc["design"]==sha("design.json")
    raw=gzip.decompress((HERE/"host.jsonl.gz").read_bytes())
    assert doc["trace"]==sha("host.jsonl.gz") and digest(raw)==doc["plain"]
    rows=list(map(json.loads,raw.splitlines()))
    tab=(HERE/"bank.bin").read_bytes()
    assert digest(tab)==json.loads((HERE/"design.json").read_bytes())["bin"]
    targets={}
    for a in ARCH:
        text=ir(a,tab)
        obj,asm=h.target_obj(isa,text,a)
        entries=[isa.image(obj,n+"_p")[:2] for n in FN]
        assert all(tab in b"".join(mp.values()) for pc,mp in entries)
        sim=getattr(isa,h.ARCH[a][3])
        hist=defaultdict(Counter)
        for r in rows:
            f,w=r[:2]
            z,n=sim(*entries[f],(w,0))
            assert z==r[4],(a,FN[f],hex(w),z,r[4])
            r.append(n)
            hist[FN[f]+"/"+str(w//S)+"/"+("out","guard","hit")[min(z,2)]][n]+=1
        off,=struct.unpack_from("<I",obj,32)
        step,n=struct.unpack_from("<HH",obj,46)
        sec=[struct.unpack_from("<10I",obj,off+i*step) for i in range(n)]
        size=sum(t[5] for t in sec if t[2]&2)
        files={a+".elf":obj,a+".s":asm.encode("ascii")}
        for n,b in files.items():
            (HERE/n).write_bytes(b)
        targets[a]={"alloc":size,"ir":digest(text.encode()),"paths":dict(hist),"files":{n:digest(b) for n,b in files.items()}}
        print(a,size,{n:list(v) for n,v in hist.items()},flush=True)
    raw="".join(json.dumps(r,separators=(",",":"))+"\n" for r in rows).encode()
    (HERE/"trace.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    return {"driver":sha("target.py"),"host":sha("host.json"),"pins":pins,"calls":2*len(rows),
            "llvm":isa.llvm.llvm_version_info,"targets":targets,"columns":doc["columns"]+" rv m0",
            "trace":sha("trace.jsonl.gz"),"plain":digest(raw)}


if __name__=="__main__":
    save("target.json",run())
