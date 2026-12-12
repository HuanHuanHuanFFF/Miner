"""Both public projections, charged once for their common table."""
from collections import Counter,defaultdict
import gzip
import json
import struct

from synth import HERE,M,BASE,N,S,T,FN,ARCH,helper,sha,digest,save


def ir(table):
    vals=", ".join(f"i32 {v}" for v, in struct.iter_unpack("<I",table))
    src=f"@bank = internal constant [{2*N} x i32] [{vals}], align 4\n"
    for f,name in enumerate(FN):
        src+=f"""define dso_local i32 @{name}_p(i32 %w) nounwind {{
entry:
  %a = shl i32 %w, {f}
  %k = sub i32 %a, {(BASE-M*f)<<f}
  %in = icmp ult i32 %k, {N*2*T<<f}
  br i1 %in, label %body, label %out
body:
  %ix = lshr i32 %k, {16+f}
  %off = shl i32 %ix, 1
  %r = getelementptr inbounds i32, ptr @bank, i32 %off
  %r1 = getelementptr inbounds i32, ptr %r, i32 1
  %b = load i32, ptr %r, align 4
  %c = load i32, ptr %r1, align 4
  %frac = trunc i32 %w to i16
  %t = sext i16 %frac to i32
  %coarse = and i32 %b, 255
  %l0 = lshr i32 %b, 3
  %l = and i32 %l0, 65504
  %u = mul i32 %l, %t
  %vv = add i32 %b, %u
  %v = ashr i32 %vv, 16
  %m = mul i32 %coarse, %t
  %p0 = sub i32 %c, %m
  %n = mul nsw i32 %v, %t
  %p1 = ashr i32 %n, 15
  %p = add i32 %p0, %p1
  %bias = add i32 %p, {0 if f else 128}
  %g = and i32 %bias, {192 if f else 448}
  %good = icmp ne i32 %g, 0
  %nz = icmp ne i32 %p, 0
  %both = and i1 %good, %nz
  br i1 {"%good" if f else "%both"}, label %accept, label %reject
accept:
  %sign = and i32 %w, {S if f else 0}
  %base = or i32 %sign, 1065353216
  %delta = lshr i32 %bias, {8 if f else 9}
  %y = sub i32 %base, %delta
  ret i32 %y
reject:
  ret i32 1
out:
  ret i32 0
}}
"""
    return src


def run():
    d=json.loads((HERE/"host.json").read_bytes())
    assert all(sha(n)==v for n,v in d["pins"].items()) and sha("host.py")==d["driver"]
    tab=(HERE/"bank.bin").read_bytes()
    assert digest(tab)==json.loads((HERE/"design.json").read_bytes())["bank"]
    inp=gzip.decompress((HERE/"host.jsonl.gz").read_bytes())
    assert sha("host.jsonl.gz")==d["trace"] and digest(inp)==d["plain"]
    rows=list(map(json.loads,inp.splitlines()))
    h,isa,pins=helper("payload-base/synth.py").helper("fused-coordinate/target.py").binding()
    text=ir(tab)
    objs={}
    for a in ARCH:
        obj,asm=h.target_obj(isa,text,a)
        entries=[isa.image(obj,n+"_p")[:2] for n in FN]
        assert all(tab in b"".join(maps.values()) for pc,maps in entries)
        sim=getattr(isa,h.ARCH[a][3])
        hist=defaultdict(Counter)
        for r in rows:
            f,w=r[:2]
            x,n=sim(*entries[f],(w,0))
            assert x==r[4],(a,FN[f],hex(w),x,r[4])
            if x==1:
                j=((w%S+M*f)-BASE)//(2*T)
                name="guard" if any(tab[8*j:8*j+8]) else "blank"
            else:
                name="hit" if x else "out"
            hist[FN[f]+"/"+name][n]+=1
            r.append(n)
        off,=struct.unpack_from("<I",obj,32)
        step,n=struct.unpack_from("<HH",obj,46)
        sec=[struct.unpack_from("<10I",obj,off+i*step) for i in range(n)]
        size=sum(t[5] for t in sec if t[2]&2)
        files={a+".elf":obj,a+".s":asm.encode("ascii")}
        for name,b in files.items():
            (HERE/name).write_bytes(b)
        objs[a]={"alloc":size,"paths":dict(hist),"files":{n:digest(b) for n,b in files.items()}}
        print(a,size,dict(hist),flush=True)
    raw="".join(json.dumps(v,separators=(",",":"))+"\n" for v in rows).encode()
    (HERE/"trace.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    return {"driver":sha("target.py"),"host":sha("host.json"),"ir":digest(text.encode()),
            "pins":pins,"llvm":isa.llvm.llvm_version_info,"objects":objs,"calls":len(rows)*2,
            "columns":d["columns"]+" rv m0","trace":sha("trace.jsonl.gz"),"plain":digest(raw)}


if __name__=="__main__":
    save("target.json",run())
