"""Both 6-MULH flows; exact column implementation for the target without MULH."""
from collections import Counter,defaultdict
import gzip
import json
import struct
from time import monotonic

from solve import HERE,BASE,M,S,ARCH,FN,MODES,prior,sha,digest,save


def ir(a,bank):
    data=", ".join(f"i32 {x}" for x, in struct.iter_unpack("<I",bank))
    text=[f"@bank = internal constant [1600 x i32] [{data}], align 4"]
    def put(s):
        v="%r"+str(len(text))
        text.append("  "+v+" = "+s)
        return v
    def op(k,x,y):
        return put(f"{k} i32 {x}, {y}")
    add=lambda x,y:op("add",x,y)
    mul=lambda x,y:op("mul",x,y)
    sr=lambda x,y:op("lshr",x,y)
    hi=lambda x:op("ashr",x,16)
    lo=lambda x:op("and",x,65535)
    def high(x,y):
        if a=="rv32im":
            p,q=[put(f"sext i32 {u} to i64") for u in (x,y)]
            v=put(f"mul i64 {p}, {q}")
            d=put(f"lshr i64 {v}, 32")
            return put(f"trunc i64 {d} to i32")
        l,h,k,j=lo(x),hi(x),lo(y),hi(y)
        p=add(mul(h,k),sr(mul(l,k),16))
        q=add(mul(j,l),lo(p))
        return add(mul(h,j),add(hi(p),hi(q)))
    for f,name in enumerate(FN):
        text.extend([f"define dso_local i32 @{name}_p(i32 %w) nounwind {{","entry:"])
        z=op("sub",op("and","%w",S-1),BASE)
        ok=op("icmp ult",z,4*M)
        text.extend([f"  br i1 {ok}, label %work, label %out","work:"])
        g=4 if f==2 else add(2*f,sr("%w",31))
        off=mul(add(mul(g,64),sr(z,19)),5)
        row=put(f"getelementptr inbounds i32, ptr @bank, i32 {off}")
        def read(i):
            p=put(f"getelementptr inbounds i32, ptr {row}, i32 {i}")
            return put(f"load i32, ptr {p}, align 4")
        t=op("xor",op("shl","%w",13),S)
        p,a0,b,c=map(read,range(1,5))
        m=high(t,a0)
        v=high(t,add(b,high(t,c)))
        s=add(m,high(m,v))
        value=add(add(p,s),high(s,high(v,v)))
        hit=op("icmp ne",op("and",value,224),0)
        text.extend([f"  br i1 {hit}, label %accept, label %out","accept:"])
        y=add(read(0),sr(value,8))
        if f==2:
            y=op("or",y,op("and","%w",S))
        text.extend([f"  ret i32 {y}","out:","  ret i32 0","}"])
    return "\n".join(text)+"\n"


def run():
    tic=monotonic()
    h,isa,pins=prior().base().helper("fused-coordinate/target.py").binding()
    s,d=[json.loads((HERE/(n+".json")).read_bytes()) for n in ("design","host")]
    assert sha("host.py")==d["driver"] and sha("core.c")==d["core"] and sha("design.json")==d["design"]
    raw=gzip.decompress((HERE/"host.jsonl.gz").read_bytes())
    assert sha("host.jsonl.gz")==d["trace"] and digest(raw)==d["plain"]
    rows=list(map(json.loads,raw.splitlines()))
    objs={}
    for a in ARCH:
        sim=getattr(isa,h.ARCH[a][3])
        for k,label in enumerate(MODES):
            bank=(HERE/(label+".bin")).read_bytes()
            assert digest(bank)==s["files"][label+".bin"]
            text=ir(a,bank)
            obj,asm=h.target_obj(isa,text,a)
            entries=[isa.image(obj,n+"_p")[:2] for n in FN]
            assert all(bank in b"".join(m.values()) for _,m in entries)
            hist=defaultdict(Counter)
            for r in rows:
                f,w=r[:2]
                y,n=sim(*entries[f],(w,0))
                assert y==r[4+k],(a,label,f,hex(w),y,r[4+k])
                r.append(n)
                path="out" if not BASE<=w%S<BASE+4*M else ("hit" if y else "miss")+str(w>>31)
                hist[FN[f]+"/"+path][n]+=1
            off,=struct.unpack_from("<I",obj,32)
            step,n=struct.unpack_from("<HH",obj,46)
            sec=[struct.unpack_from("<10I",obj,off+i*step) for i in range(n)]
            size=sum(x[5] for x in sec if x[2]&2)
            key=label+"-"+a
            files={key+".elf":obj,key+".s":asm.encode("ascii")}
            for name,b in files.items():
                (HERE/name).write_bytes(b)
            objs[key]={"ir":digest(text.encode()),"paths":dict(hist),"alloc":size,
                       "files":{name:digest(b) for name,b in files.items()}}
            print(key,size,{n:list(v) for n,v in hist.items()},flush=True)
    raw="".join(json.dumps(r,separators=(",",":"))+"\n" for r in rows).encode()
    (HERE/"trace.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    return {"driver":sha("machine.py"),"host":sha("host.json"),"objects":objs,"llvm":isa.llvm.llvm_version_info,
            "pins":pins,"trace":sha("trace.jsonl.gz"),"plain":digest(raw),"calls":len(rows)*4,
            "columns":d["columns"]+" rv_direct rv_fold m0_direct m0_fold","elapsed":round(monotonic()-tic,3)}


if __name__=="__main__":
    save("target.json",run())
