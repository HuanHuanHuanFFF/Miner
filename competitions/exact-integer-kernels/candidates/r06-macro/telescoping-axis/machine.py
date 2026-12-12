"""Same arithmetic on both ISAs; account for the variable second shift."""
from collections import Counter,defaultdict
import gzip
import json
import struct
from synth import HERE,LO,M,ARCH,base,sha,digest,save


def ir(tab):
    vals=", ".join(f"i32 {v}" for v, in struct.iter_unpack("<I",tab))
    return f"@bank = internal constant [768 x i32] [{vals}], align 4\n"+"""define dso_local i32 @axis(i32 %w) nounwind {
entry:
  %z = sub i32 %w, START
  %ok = icmp ult i32 %z, 33554432
  br i1 %ok, label %work, label %out
work:
  %index = lshr i32 %z, 17
  %off = mul i32 %index, 3
  %r = getelementptr inbounds i32, ptr @bank, i32 %off
  %r1 = getelementptr inbounds i32, ptr %r, i32 1
  %r2 = getelementptr inbounds i32, ptr %r, i32 2
  %lo = and i32 %z, 131071
  %t = sub i32 %lo, 65536
  %a = load i32, ptr %r, align 4
  %b = load i32, ptr %r1, align 4
  %m = mul i32 %a, %w
  %u = add i32 %b, %m
  %high = ashr i32 %u, 16
  %c = mul nsw i32 %high, %t
  %e = lshr i32 %z, 23
  %shift = sub i32 13, %e
  %d = ashr i32 %c, %shift
  %p = sub nsw i32 %u, %d
  %f = and i32 %p, 64512
  %pass = icmp ne i32 %f, 0
  br i1 %pass, label %accept, label %out
accept:
  %h = load i32, ptr %r2, align 4
  %y = ashr i32 %p, 16
  %word = add i32 %h, %y
  ret i32 %word
out:
  ret i32 0
}
""".replace("START",str(LO))


def run():
    d=json.loads((HERE/"host.json").read_bytes())
    assert d["driver"]==sha("host.py") and d["core"]==sha("core.c") and d["design"]==sha("design.json")
    assert sha("host.jsonl.gz")==d["trace"]
    raw=gzip.decompress((HERE/"host.jsonl.gz").read_bytes())
    assert digest(raw)==d["plain"]
    rows=list(map(json.loads,raw.splitlines()))
    table=(HERE/"bank.bin").read_bytes()
    assert digest(table)==json.loads((HERE/"design.json").read_bytes())["bin"]
    text=ir(table)
    h,isa,pins=base().parent().helper("fused-coordinate/target.py").binding()
    objs={}
    for a in ARCH:
        obj,asm=h.target_obj(isa,text,a)
        sim=getattr(isa,h.ARCH[a][3])
        pc,maps,sizes,rel=isa.image(obj,"axis")
        assert table in b"".join(maps.values())
        hist=defaultdict(Counter)
        for r in rows:
            w=r[0]
            x,n=sim(pc,maps,(w,0))
            assert x==r[3],(a,hex(w),hex(x),r[3])
            r.append(n)
            hist["hit" if x else "decline" if LO<=w<LO+4*M else "out"][n]+=1
        off,=struct.unpack_from("<I",obj,32)
        step,n=struct.unpack_from("<HH",obj,46)
        sec=[struct.unpack_from("<10I",obj,off+i*step) for i in range(n)]
        size=sum(x[5] for x in sec if x[2]&2)
        files={a+".elf":obj,a+".s":asm.encode("ascii")}
        for name,b in files.items():
            (HERE/name).write_bytes(b)
        objs[a]={"alloc":size,"sections":sizes,"reloc":rel,"paths":dict(hist),
                 "files":{name:digest(b) for name,b in files.items()}}
        print(a,size,hist,flush=True)
    raw="".join(json.dumps(r,separators=(",",":"))+"\n" for r in rows).encode()
    (HERE/"trace.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    return {"driver":sha("machine.py"),"host":sha("host.json"),"ir":digest(text.encode()),"pins":pins,
            "calls":len(rows)*2,"llvm":isa.llvm.llvm_version_info,"objects":objs,
            "trace":sha("trace.jsonl.gz"),"plain":digest(raw),"columns":d["columns"]+" rv m0"}


if __name__=="__main__":
    save("target.json",run())
