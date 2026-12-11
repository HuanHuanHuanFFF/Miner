"""Word-for-word RV32IM / Thumb v6-M replay. Each object has all three functions."""
from collections import defaultdict,Counter
import gzip
import json
import struct
from time import monotonic

from synth import HERE,ARCH,FN,S,N,START,helper,digest,sha,save


def ir(arch,short,table):
    vals=", ".join(f"i32 {x}" for x, in struct.iter_unpack("<I",table))
    text=[f"@rows = internal constant [768 x i32] [{vals}], align 4"]
    def put(cmd):
        v="%r"+str(len(text))
        text.append(f"  {v} = {cmd}")
        return v
    def op(k,x,y):
        return put(f"{k} i32 {x}, {y}")
    def add(x,y):
        return op("add",x,y)
    def mul(x,y):
        return op("mul",x,y)
    def right(x,b):
        return op("ashr",x,b)
    def lo(x,b):
        return op("and",x,(1<<b)-1)
    def sh(x,b):
        return op("shl",x,b)
    def split(t,c):
        return add(right(mul(t,right(c,14)),4),right(mul(t,lo(c,14)),18))
    def high(t,c):
        if arch=="rv32im":
            a,b = [put(f"sext i32 {v} to i64") for v in (c,t)]
            product=put(f"mul i64 {a}, {b}")
            v=put(f"lshr i64 {product}, 32")
            return put(f"trunc i64 {v} to i32")
        a,b=lo(c,16),lo(t,16)
        m,n=right(c,16),right(t,16)
        r=add(mul(m,b),op("lshr",mul(a,b),16))
        q=add(mul(a,n),lo(r,16))
        return add(mul(m,n),add(right(r,16),right(q,16)))
    for f,name in enumerate(FN):
        text.extend([f"define dso_local i32 @{name}_p(i32 %w) nounwind {{","entry:"])
        inside=op("icmp eq",op("lshr",sh("%w",1),24),127)
        text.extend([f"  br i1 {inside}, label %body, label %fail","body:"])
        idx=op("lshr",op("xor","%w",sh("%w",8)),26)
        addr=sh(add(idx,64*f),2)
        p=put(f"getelementptr inbounds i32, ptr @rows, i32 {addr}")
        def rd(i):
            ptr=put(f"getelementptr inbounds i32, ptr {p}, i32 {i}")
            return put(f"load i32, ptr {ptr}, align 4")
        H,c0,c1,c2=map(rd,range(4))
        low=put(f"trunc i32 {H} to i16")
        c=put(f"sext i16 {low} to i32")
        u=op("xor",sh("%w",14),S)
        if short:
            t=right(u,14)
            v=add(c2,right(mul(right(t,3),c),15))
            v=add(c1,split(t,v))
            raw=add(c0,split(t,v))
        else:
            raw=add(c0,high(u,add(c1,high(u,add(c2,high(u,c))))))
        good=op("icmp ne",op("and",raw,240),0)
        text.extend([f"  br i1 {good}, label %return, label %fail","return:"])
        y=add(H,op("lshr",raw,8))
        text.extend([f"  ret i32 {y}","fail:","  ret i32 0","}"])
    return "\n".join(text)+"\n"


def main():
    tic=monotonic()
    host=json.loads((HERE/"host.json").read_bytes())
    assert all(sha(n)==v for n,v in host["sources"].items())
    assert sha("host.jsonl.gz")==host["trace"]
    b=gzip.decompress((HERE/"host.jsonl.gz").read_bytes())
    assert digest(b)==host["raw"]
    calls=list(map(json.loads,b.splitlines()))
    t,isa,pins=helper("fused-coordinate/target.py").binding()
    table=(HERE/"bank.bin").read_bytes()
    assert digest(table)==json.loads((HERE/"design.json").read_bytes())["table"]
    stats={}
    for arch in ARCH:
        run=getattr(isa,t.ARCH[arch][3])
        for short in (0,1):
            code=ir(arch,short,table)
            obj,asm=t.target_obj(isa,code,arch)
            lab=("split-" if short else "full-")+arch
            entries=[]
            for fn in FN:
                pc,maps,sizes,rel=isa.image(obj,fn+"_p")
                assert table in b"".join(maps.values())
                entries.append((pc,maps))
            fees=defaultdict(Counter)
            for c in calls:
                f,w=c[:2]
                out,count=run(*entries[f],(w,0))
                assert out==c[4+short],(fn,hex(w),hex(out),hex(c[4+short]))
                where="hit" if out else "guard" if (w>>23&255)==127 else "outer"
                fees[FN[f]+":"+where][count]+=1
                c.append(count)
            blobs={lab+".s":asm.encode("ascii"),lab+".elf":obj}
            for n,blob in blobs.items():
                (HERE/n).write_bytes(blob)
            stats[lab]={"sections":sizes,"relocations":rel,"ir":digest(code.encode()),
                       "files":{n:digest(q) for n,q in blobs.items()},
                       "fees":{k:t.slim_hist(v) for k,v in sorted(fees.items())}}
            print(lab,sizes,{k:(min(v),max(v)) for k,v in fees.items()},flush=True)
    raw="".join(json.dumps(r,separators=(",",":"))+"\n" for r in calls).encode()
    (HERE/"trace.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    save("target.json",{"driver":sha("machine.py"),"host":sha("host.json"),
                       "llvm":isa.llvm.llvm_version_info,"helpers":pins,
                       "columns":host["columns"]+" r_full r_split m_full m_split",
                       "rows":len(calls),"calls":len(calls)*4,"objects":stats,
                       "plain":digest(raw),"trace":sha("trace.jsonl.gz"),"seconds":round(monotonic()-tic,3)})


if __name__=="__main__":
    main()
