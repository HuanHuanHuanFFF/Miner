"""Both arithmetic contracts on both targets. No per-ISA mathematical shortcut."""
from collections import defaultdict,Counter
import gzip
import json
import struct
from time import monotonic

from models import HERE,BASE,FN,ARCH,MODES,S,sha,digest,parent,save


def code(k,bank):
    buf=", ".join(f"i32 {x}" for x, in struct.iter_unpack("<I",bank))
    text=[f"@bank = internal constant [{len(bank)//4} x i32] [{buf}], align 4"]
    def ins(s):
        v="%r"+str(len(text))
        text.append("  "+v+" = "+s)
        return v
    def op(n,a,b):
        return ins(f"{n} i32 {a}, {b}")
    def add(a,b):
        return op("add",a,b)
    def mul(a,b):
        return op("mul",a,b)
    def right(a,b):
        return op("ashr",a,b)
    for f,fn in enumerate(FN):
        text.extend([f"define dso_local i32 @{fn}_p(i32 %w) nounwind {{","entry:"])
        flag=op("icmp eq",op("lshr",op("shl","%w",1),24),127)
        text.extend([f"  br i1 {flag}, label %body, label %refuse","body:"])
        i=op("lshr",op("xor","%w",op("shl","%w",8)),24)
        if k and f==2:
            i=op("and",op("lshr","%w",16),127)
        offset=mul(add(i,256*f),4-k)
        def get(j):
            addr=ins(f"getelementptr inbounds i32, ptr @bank, i32 {add(offset,j)}")
            return ins(f"load i32, ptr {addr}, align 4")
        if k:
            b,l,c=map(get,range(3))
            if f==2:
                h=op("or",op("and","%w",S),BASE[4])
            else:
                sign=op("icmp slt","%w",0)
                h=ins(f"select i1 {sign}, i32 {BASE[2*f+1]}, i32 {BASE[2*f]}")
        else:
            h,b,l,c=map(get,range(4))
        a0=ins(f"trunc i32 {c if k else h} to i16")
        a=ins(f"sext i16 {a0} to i32")
        t=add(op("and","%w",65535),-32768)
        m=mul(a,t)
        v=right(c if f==1 else add(c,right(m,4 if not f else 3)),15)
        r=right(add(l,mul(t,v)),15)
        p=add(add(b,m),right(mul(t,r),15))
        keep=op("icmp ne",op("and",p,240),0)
        text.extend([f"  br i1 {keep}, label %hit, label %refuse","hit:"])
        y=add(h,op("lshr",p,8))
        text.extend([f"  ret i32 {y}","refuse:","  ret i32 0","}"])
    return "\n".join(text)+"\n"


def sections(obj):
    head=struct.unpack_from("<16sHHIIIIIHHHHHH",obj)
    sh=[struct.unpack_from("<10I",obj,head[6]+i*head[11]) for i in range(head[12])]
    sect=sh[head[13]]
    labels=obj[sect[4]:sect[4]+sect[5]]
    return {labels[q[0]:].split(b"\0")[0].decode():q[5] for q in sh if q[5] and q[2]&2}


def emit():
    tic=monotonic()
    h,isa,pins=parent().helper("fused-coordinate/target.py").binding()
    host=json.loads((HERE/"host.json").read_bytes())
    for k,n in (("kernel","core.c"),("test","host.c"),("driver","host.py"),("design","design.json")):
        assert sha(n)==host[k]
    raw=gzip.decompress((HERE/"host.jsonl.gz").read_bytes())
    assert digest(raw)==host["plain"] and sha("host.jsonl.gz")==host["trace"]
    rows=list(map(json.loads,raw.splitlines()))
    meta={}
    for a in ARCH:
        run=getattr(isa,h.ARCH[a][3])
        for k,mode in enumerate(MODES):
            table=(HERE/(mode+".bin")).read_bytes()
            assert sha(mode+".bin")==json.loads((HERE/"design.json").read_bytes())["files"][mode+".bin"]
            module=code(k,table)
            obj,asm=h.target_obj(isa,module,a)
            entries=[]
            for name in FN:
                pc,maps,sz,rel=isa.image(obj,name+"_p")
                assert table in b"".join(maps.values())
                entries.append((pc,maps))
            alloc=sections(obj)
            assert alloc[".rodata"]==len(table)
            counts=defaultdict(Counter)
            for r in rows:
                f,w=r[:2]
                v,n=run(*entries[f],(w,0))
                assert r[4+k]==v,(a,mode,f,hex(w),v,r[4+k])
                key="hit" if v else "guard" if (w>>23&255)==127 else "outside"
                counts[FN[f]+":"+key][n]+=1
                r.append(n)
            label=mode+"-"+a
            blobs={label+".elf":obj,label+".s":asm.encode("ascii")}
            for n,b in blobs.items():
                (HERE/n).write_bytes(b)
            meta[label]={"ir":digest(module.encode()),"alloc":alloc,"relocations":rel,
                         "files":{n:digest(b) for n,b in blobs.items()},"paths":dict(counts)}
            print(label,alloc,{n:sorted(v) for n,v in counts.items()},flush=True)
    raw="".join(json.dumps(r,separators=(",",":"))+"\n" for r in rows).encode()
    (HERE/"trace.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    save("target.json",{"driver":sha("target.py"),"host":sha("host.json"),"helper":pins,
                        "llvm":isa.llvm.llvm_version_info,"objects":meta,"calls":len(rows)*4,
                        "columns":host["columns"]+" rv_four rv_three m0_four m0_three",
                        "trace":sha("trace.jsonl.gz"),"plain":digest(raw),"seconds":round(monotonic()-tic,3)})


if __name__=="__main__":
    emit()
