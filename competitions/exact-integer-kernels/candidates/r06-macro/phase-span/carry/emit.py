"""Companion ELF replay of native MULHU/MULHSU and exact Thumb-v6M split."""
from collections import Counter
import gzip
import json
from pathlib import Path
import struct
from build import HERE,FN,LO,K,D,S,sha,stamp,dump,machine


HERE=Path(__file__).resolve().parent
def dump(n,obj):
    (HERE/n).write_bytes((json.dumps(obj,indent=2)+'\n').encode())

def ir(tgt,table):
    values=", ".join(f"i32 {v}" for v, in struct.iter_unpack("<I",table))
    buf=[f"@bank = internal constant [{len(table)//4} x i32] [{values}], align 4"]
    def put(t):
        r="%r"+str(len(buf))
        buf.append(f"  {r} = {t}")
        return r
    def op(k,a,b):return put(f"{k} i32 {a}, {b}")
    def add(a,b):return op("add",a,b)
    def sub(a,b):return op("sub",a,b)
    def mul(a,b):return op("mul",a,b)
    def rs(a,b):return op("lshr",a,b)
    def sh(a,b):return op("shl",a,b)
    def mask(a,b):return op("and",a,b)
    def high(x,y,signed):
        if tgt=="rv32im":
            l=put(f"zext i32 {x} to i64")
            r=put(f"{'sext' if signed else 'zext'} i32 {y} to i64")
            p=put(f"mul i64 {l}, {r}")
            q=put(f"lshr i64 {p}, 32")
            return put(f"trunc i64 {q} to i32")
        a,b=rs(x,16),mask(x,65535)
        c,d=rs(y,16),mask(y,65535)
        t=add(mul(a,d),rs(mul(b,d),16))
        v=add(mul(b,c),mask(t,65535))
        h=add(mul(a,c),add(rs(t,16),rs(v,16)))
        return sub(h,mask(x,op("ashr",y,31))) if signed else h
    w="%w"
    for f,name in enumerate(FN):
        buf.extend([f"define dso_local i32 @{name}_r(i32 %w) nounwind {{","entry:"])
        z=sub(w,LO[f]) if f==2 else sub(LO[f]+D-1,w)
        ok=op("icmp ult",z,D)
        buf.extend([f"  br i1 {ok}, label %active, label %out","active:"])
        addr=sh(add(rs(z,17),256*f),1)
        ptr=put(f"getelementptr inbounds i32, ptr @bank, i32 {addr}")
        b=put(f"load i32, ptr {ptr}, align 4")
        pd=put(f"getelementptr inbounds i32, ptr {ptr}, i32 1")
        d=put(f"load i32, ptr {pd}, align 4")
        L=add(b,rs(mul(mask(b,127 if f==2 else 511),z),2 if f==2 else 3))
        p=add(d,high(sh(z,7),L,f==2))
        accept=op("icmp ne",mask(p,224 if f==2 else 240),0)
        buf.extend([f"  br i1 {accept}, label %good, label %miss","good:"])
        y=sub(w,rs(p,8)) if f==2 else add(K[f],rs(p,8))
        buf.extend([f"  ret i32 {y}","miss:","  ret i32 1","out:","  ret i32 0","}"])
    return "\n".join(buf)+"\n"


def main():
    start=stamp()
    src=(HERE/"host.json").read_bytes()
    meta=json.loads(src)
    assert all(sha((HERE/k).read_bytes())==v for k,v in meta["files"].items())
    t,isa,pins=machine.helper()
    table=(HERE/"bank.bin").read_bytes()
    rows=[list(x) for x in struct.iter_unpack("<4I",gzip.decompress((HERE/"host.u32le.gz").read_bytes()))]
    report={}
    for tgt in ("rv32im","thumbv6m"):
        run=getattr(isa,t.ARCH[tgt][3])
        code=ir(tgt,table)
        obj,asm=t.target_obj(isa,code,tgt)
        pcs=[]
        for fn in FN:
            pc,maps,size,rel=isa.image(obj,fn+"_r")
            pcs.append((pc,maps))
        assert sum(v for k,v in size.items() if k.startswith(".rodata"))==len(table)
        counts={}
        for r in rows:
            f,w=r[:2]
            y,n=run(*pcs[f],w)
            assert y==r[3],(tgt,FN[f],hex(w),hex(y),hex(r[3]))
            cat=FN[f]+("out" if y==0 else "miss" if y==1 else "hit")
            counts.setdefault(cat,Counter())[n]+=1
            r.append(n)
        path=HERE/(tgt+".s")
        path.write_bytes(asm.encode())
        report[tgt]={"sizes":size,"relocations":rel,"costs":counts,
                     "elf":sha(obj),"ir":sha(code.encode()),"asm":sha(path.read_bytes())}
        print(tgt,size,counts)
    flow=gzip.compress(b"".join(struct.pack("<6I",*r) for r in rows),mtime=0)
    (HERE/"target.u32le.gz").write_bytes(flow)
    dump("target.json",{"start":start,"finish":stamp(),"source":sha(Path(__file__).read_bytes()),
         "host":sha(src),"helpers":pins,"cases":report,"trace":sha(flow),"llvm":isa.llvm.llvm_version_info,
         "columns":meta["columns"]+list(report),"calls":len(rows)*2})


if __name__=="__main__":
    main()
