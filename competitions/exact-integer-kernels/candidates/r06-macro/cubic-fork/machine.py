"""Each standalone target object has the three raw-word entry points and one table."""
from collections import Counter,defaultdict
import gzip
import json
import struct
from time import monotonic

from synth import HERE,M,BASE,S,FN,ARCH,base,digest,sha,save


def ir(tab):
    init=", ".join(f"i32 {v}" for v, in struct.iter_unpack("<I",tab))
    text=f"@bank = internal constant [3840 x i32] [{init}], align 4\n"
    for f,name in enumerate(FN):
        text+=f"""define dso_local i32 @{name}_p(i32 %w) nounwind {{
entry:
  %x = and i32 %w, 2147483647
  %q = sub i32 %x, {BASE}
  %ok = icmp ult i32 %q, {3*M}
  br i1 %ok, label %body, label %out
body:
  %s = lshr i32 %w, 31
  %g = add i32 %s, {2*f}
  %b0 = mul i32 {"4" if f==2 else "%g"}, 192
  %b1 = lshr i32 %q, 17
  %ix = add i32 %b0, %b1
  %off = shl i32 %ix, 2
  %r = getelementptr inbounds i32, ptr @bank, i32 %off
  %r1 = getelementptr inbounds i32, ptr %r, i32 1
  %r2 = getelementptr inbounds i32, ptr %r, i32 2
  %r3 = getelementptr inbounds i32, ptr %r, i32 3
  %A = load i32, ptr %r, align 4
  %B = load i32, ptr %r1, align 4
  %C = load i32, ptr %r3, align 4
  %low = and i32 %w, 131071
  %t = sub i32 %low, 65536
  %m = mul i32 %A, {"%x" if f==2 else "%w"}
  %u = add i32 %m, %B
  %v0 = ashr i32 %u, 13
  %v1 = mul nsw i32 %v0, %t
  %v = ashr i32 %v1, 15
  %half = trunc i32 %C to i16
  %D = sext i16 %half to i32
  %n0 = mul nsw i32 %D, %t
  %n1 = add nsw i32 %C, %n0
  %n = ashr i32 %n1, 16
  %p0 = mul nsw i32 %v, %n
  %p1 = ashr i32 %p0, 10
  %p = add nsw i32 %u, %p1
  %test = and i32 %p, 1792
  %hit = icmp ne i32 %test, 0
  br i1 %hit, label %accept, label %out
accept:
  %H = load i32, ptr %r2, align 4
  %delta = ashr i32 %p, 11
  %res = add i32 %delta, %H
  %sign = and i32 %w, {S if f==2 else 0}
  %result = or i32 %res, %sign
  ret i32 %result
out:
  ret i32 0
}}
"""
    return text


def run():
    start=monotonic()
    h,isa,pins=base().helper("fused-coordinate/target.py").binding()
    d=json.loads((HERE/"host.json").read_bytes())
    assert all(sha(n)==z for n,z in d["pins"].items())
    raw=gzip.decompress((HERE/"host.jsonl.gz").read_bytes())
    assert sha("host.jsonl.gz")==d["trace"] and digest(raw)==d["plain"]
    rows=list(map(json.loads,raw.splitlines()))
    table=(HERE/"bank.bin").read_bytes()
    assert digest(table)==json.loads((HERE/"design.json").read_bytes())["data"]
    src=ir(table)
    records={}
    for a in ARCH:
        obj,asm=h.target_obj(isa,src,a)
        sim=getattr(isa,h.ARCH[a][3])
        entries=[isa.image(obj,n+"_p")[:2] for n in FN]
        assert all(table in b"".join(mp.values()) for pc,mp in entries)
        hist=defaultdict(Counter)
        for r in rows:
            f,w=r[:2]
            y,n=sim(*entries[f],(w,0))
            assert y==r[4],(a,FN[f],hex(w),y,r[4])
            r.append(n)
            name="out" if not BASE<=w%S<BASE+3*M else ("hit" if y else "miss")+str(w>>31)
            hist[FN[f]+"/"+name][n]+=1
        off,=struct.unpack_from("<I",obj,32)
        step,n=struct.unpack_from("<HH",obj,46)
        sec=[struct.unpack_from("<10I",obj,off+i*step) for i in range(n)]
        size=sum(x[5] for x in sec if x[2]&2)
        files={a+".elf":obj,a+".s":asm.encode("ascii")}
        for n,b in files.items():
            (HERE/n).write_bytes(b)
        records[a]={"alloc":size,"paths":dict(hist),"files":{n:digest(b) for n,b in files.items()}}
        print(a,size,{k:list(v) for k,v in hist.items()},flush=True)
    raw="".join(json.dumps(v,separators=(",",":"))+"\n" for v in rows).encode()
    (HERE/"trace.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    return {"driver":sha("machine.py"),"host":sha("host.json"),"ir":digest(src.encode()),
            "llvm":isa.llvm.llvm_version_info,"pins":pins,"calls":2*len(rows),"objects":records,
            "trace":sha("trace.jsonl.gz"),"plain":digest(raw),"columns":d["columns"]+" rv m0",
            "elapsed":round(monotonic()-start,3)}


if __name__=="__main__":
    save("target.json",run())
