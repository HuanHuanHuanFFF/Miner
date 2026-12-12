"""LLVM equivalent high and split expressions; replay paired and dedicated negative layouts."""
from collections import Counter
import gzip
import json
from pathlib import Path
import struct
from synth import HERE,S,sha,stamp,dump,machine,bank


def ir(tgt,only,table):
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
    def select(cond,a,b):return put(f"select i1 {cond}, i32 {a}, i32 {b}")
    def high(x,y):
        if tgt=="rv32im":
            l=put(f"zext i32 {x} to i64")
            r=put(f"zext i32 {y} to i64")
            p=put(f"mul i64 {l}, {r}")
            q=put(f"lshr i64 {p}, 32")
            return put(f"trunc i64 {q} to i32")
        a,b=rs(x,16),mask(x,65535)
        c,d=rs(y,16),mask(y,65535)
        t=add(mul(a,d),rs(mul(b,d),16))
        v=add(mul(b,c),mask(t,65535))
        return add(mul(a,c),add(rs(t,16),rs(v,16)))
    w="%w"
    K=bank.K
    for f,name in enumerate(bank.FN):
        buf.extend([f"define dso_local i32 @{name}_r(i32 %w) nounwind {{","entry:"])
        ok=op("icmp eq",rs(w,23),383) if only else op("icmp eq",rs(sh(w,1),24),127)
        buf.extend([f"  br i1 {ok}, label %active, label %out","active:"])
        j=mask(rs(w,15),255)
        if only:
            i=add(j,f*256)
            prefix=K[2*f+1] if f!=2 else K[4]+S
        elif f==2:
            i=add(j,4*256)
            prefix=add(K[4],mask(w,S))
        else:
            i=add(add(j,2*f*256),sh(rs(w,31),8))
            neg=op("icmp slt",w,0)
            prefix=select(neg,K[2*f+1],K[2*f])
        ptr=put(f"getelementptr inbounds i32, ptr @bank, i32 {sh(i,1)}")
        b=put(f"load i32, ptr {ptr}, align 4")
        pd=put(f"getelementptr inbounds i32, ptr {ptr}, i32 1")
        d=put(f"load i32, ptr {pd}, align 4")
        step=mul(mask(b,511),mask(w,0x7fffffff) if f==2 else w)
        L=sub(b,step) if only or f!=0 else select(neg,sub(b,step),add(b,step))
        axis=w if f==2 else op("xor",w,-1 if only else op("ashr",w,31))
        p=add(d,high(sh(axis,9),L))
        accept=op("icmp ne",mask(p,224),0)
        buf.extend([f"  br i1 {accept}, label %good, label %miss","good:"])
        y=add(prefix,rs(p,8))
        buf.extend([f"  ret i32 {y}","miss:","  ret i32 1","out:","  ret i32 0","}"])
    return "\n".join(buf)+"\n"


def main():
    start=stamp()
    src=(HERE/"host.json").read_bytes()
    meta=json.loads(src)
    assert all(sha((HERE/k).read_bytes())==v for k,v in meta["files"].items())
    t,isa,pins=machine.helper()
    table=(HERE/"bank.bin").read_bytes()
    neg=b"".join(table[i*2048:(i+1)*2048] for i in (1,3,4))
    rows=[list(x) for x in struct.iter_unpack("<5I",gzip.decompress((HERE/"host.u32le.gz").read_bytes()))]
    report={}
    for tgt in ("rv32im","thumbv6m"):
        run=getattr(isa,t.ARCH[tgt][3])
        for only in (0,1):
            body=neg if only else table
            code=ir(tgt,only,body)
            key=tgt+("-negative" if only else "-paired")
            obj,asm=t.target_obj(isa,code,tgt)
            pcs=[]
            for fn in bank.FN:
                pc,maps,size,rel=isa.image(obj,fn+"_r")
                pcs.append((pc,maps))
            assert sum(v for k,v in size.items() if k.startswith(".rodata"))==len(body)
            counts={}
            for r in rows:
                f,w=r[:2]
                y,n=run(*pcs[f],w)
                assert y==r[3+only],(key,bank.FN[f],hex(w),hex(y),hex(r[3+only]))
                cat=bank.FN[f]+("-" if w&S else "+")+("out" if y==0 else "miss" if y==1 else "hit")
                counts.setdefault(cat,Counter())[n]+=1
                r.append(n)
            path=HERE/(key+".s")
            path.write_bytes(asm.encode())
            report[key]={"sizes":size,"relocations":rel,"costs":counts,
                         "elf":sha(obj),"ir":sha(code.encode()),"asm":sha(path.read_bytes())}
            print(key,size,{k:v for k,v in counts.items() if k.endswith("hit")})
    flow=gzip.compress(b"".join(struct.pack("<9I",*r) for r in rows),mtime=0)
    (HERE/"target.u32le.gz").write_bytes(flow)
    dump("target.json",{"start":start,"finish":stamp(),"source":sha(Path(__file__).read_bytes()),
         "host":sha(src),"helpers":pins,"cases":report,"trace":sha(flow),"llvm":isa.llvm.llvm_version_info,
         "columns":meta["columns"]+list(report),"calls":len(rows)*4})


if __name__=="__main__":
    main()
