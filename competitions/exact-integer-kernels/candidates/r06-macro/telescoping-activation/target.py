"""Paired instruction replay, standalone LLVM companion for the same C11 expressions."""
from collections import Counter
from hashlib import sha256
import gzip
import json
import struct

from design import HERE,ARCH,adapters,sha,save,stamp


def ir(raw):
    data=", ".join(f"i32 {v}" for v, in struct.iter_unpack("<I",raw))
    return f"""@bank = internal constant [1024 x i32] [{data}], align 4
define dso_local i32 @tangent(i32 %w) nounwind {{
entry:
  %mag = shl i32 %w, 1
  %z = sub i32 %mag, {0x77ff0000}
  %inside = icmp ult i32 %z, {1<<26}
  br i1 %inside, label %work, label %outer
work:
  %idx = lshr i32 %z, 17
  %off = shl i32 %idx, 1
  %r = getelementptr inbounds i32, ptr @bank, i32 %off
  %r1 = getelementptr inbounds i32, ptr %r, i32 1
  %ac = load i32, ptr %r, align 4
  %U = load i32, ptr %r1, align 4
  %tail = trunc i32 %w to i16
  %t = sext i16 %tail to i32
  %aa = trunc i32 %ac to i16
  %A = sext i16 %aa to i32
  %m = mul nsw i32 %A, %t
  %u = add nsw i32 %U, %m
  %v = ashr i32 %u, 16
  %n = mul nsw i32 %v, %t
  %d = ashr i32 %n, 7
  %p = add nsw i32 %u, %d
  %guard = and i32 %p, {0x7e00}
  %ok = icmp ne i32 %guard, 0
  br i1 %ok, label %hit, label %reject
hit:
  %H = ashr i32 %ac, 16
  %delta = ashr i32 %p, 15
  %base = add i32 %w, %H
  %y = add i32 %base, %delta
  ret i32 %y
reject:
  ret i32 1
outer:
  ret i32 0
}}
"""


def alloc(obj):
    pos,=struct.unpack_from("<I",obj,32)
    size,n,k=struct.unpack_from("<HHH",obj,46)
    h=[struct.unpack_from("<10I",obj,pos+i*size) for i in range(n)]
    s=obj[h[k][4]:][:h[k][5]]
    return {s[v[0]:].split(b"\0")[0].decode():v[5] for v in h if v[2]&2}


def run():
    start=stamp()
    c=json.loads((HERE/"host.json").read_bytes())
    assert all(sha(n)==v for n,v in c["files"].items())
    rows=[list(v) for v in struct.iter_unpack("<3I",gzip.decompress((HERE/"host.u32le.gz").read_bytes()))]
    _,machine=adapters()
    t,isa,pins=machine.helper()
    raw=(HERE/"bank.bin").read_bytes()
    text=ir(raw)
    cases={}
    for a in ARCH:
        obj,asm=t.target_obj(isa,text,a)
        pc,maps,sizes,rel=isa.image(obj,"tangent")
        assert raw in maps.values()
        sim=getattr(isa,t.ARCH[a][3])
        counts={k:Counter() for k in ("outer","miss","hit")}
        for row in rows:
            w,_,v=row[:3]
            y,n=sim(pc,maps,w)
            assert y==v,(a,hex(w),hex(y),hex(v))
            counts[("outer","miss","hit")[min(2,y)]][n]+=1
            row.append(n)
        files={a+".s":asm.encode(),a+".elf":obj}
        for name,b in files.items():
            (HERE/name).write_bytes(b)
        cases[a]={"fees":counts,"sections":sizes,"alloc":alloc(obj),"relocations":rel,
                  "cpu":t.ARCH[a][:3],"files":{k:sha(k) for k in files}}
        print(a,alloc(obj),counts)
    (HERE/"target.u32le.gz").write_bytes(gzip.compress(b"".join(struct.pack("<5I",*r) for r in rows),mtime=0))
    return {"start":start,"finish":stamp(),"driver":sha("target.py"),"host":sha("host.json"),
            "bindings":pins,"objects":cases,"ir":sha256(text.encode()).hexdigest(),
            "llvm":isa.llvm.llvm_version_info,"build":"O2 static small",
            "columns":"w exact probe rv32im thumbv6m","calls":2*len(rows),"trace":sha("target.u32le.gz")}


if __name__=="__main__":
    save("target.json",run())
