"""Two low multiplies from the original input to the guarded rank."""
from collections import Counter,defaultdict
import gzip
import json
import struct

from synth import HERE,ARCH,MODES,LO,sha,digest,parent,tool,save


def ir(both,table):
    vals=", ".join(f"i32 {v}" for v, in struct.iter_unpack("<I",table))
    decl=f"@bank = internal constant [{len(table)//4} x i32] [{vals}], align 4"
    head="""define dso_local i32 @probe(i32 %w) nounwind {
entry:
  %q = sub i32 %w, 3212836864
  %ok = icmp ult i32 %q, LIMIT
  br i1 %ok, label %body, label %out
body:
""".replace("LIMIT",str(1<<(23+both)))
    v="""  %ge = icmp uge i32 %q, 8388608
  %v0 = shl i32 %q, 1
  %v1 = sub i32 %v0, 8388608
  %v = select i1 %ge, i32 %v1, i32 %q
""" if both else "  %v = add i32 %q, 0\n"
    tail="""  %index = lshr i32 %v, 16
  %off = mul i32 %index, 3
  %r = getelementptr inbounds i32, ptr @bank, i32 %off
  %r1 = getelementptr inbounds i32, ptr %r, i32 1
  %r2 = getelementptr inbounds i32, ptr %r, i32 2
  %lo = and i32 %v, 65535
  %t = sub i32 %lo, 32768
  %a = load i32, ptr %r, align 4
  %b = load i32, ptr %r1, align 4
  %m = mul i32 %a, %w
  %u = add i32 %b, %m
  %high = ashr i32 %u, 16
  %c = mul i32 %high, %t
  %d = ashr i32 %c, 8
  %p = sub i32 %u, %d
  %f = and i32 %p, 14336
  %pass = icmp ne i32 %f, 0
  br i1 %pass, label %accept, label %out
accept:
  %h = load i32, ptr %r2, align 4
  %y = ashr i32 %p, 14
  %word = add i32 %h, %y
  ret i32 %word
out:
  ret i32 0
}
"""
    return decl+"\n"+head+v+tail


def run():
    host=json.loads((HERE/"host.json").read_bytes())
    assert all(sha(n)==z for n,z in host["files"].items())
    raw=gzip.decompress((HERE/"host.jsonl.gz").read_bytes())
    assert host["trace"]==sha("host.jsonl.gz") and host["plain"]==digest(raw)
    rows=list(map(json.loads,raw.splitlines()))
    h,isa,pins=parent().helper("fused-coordinate/target.py").binding()
    objs={}
    for a in ARCH:
        sim=getattr(isa,h.ARCH[a][3])
        for k,mode in enumerate(MODES):
            bank=(HERE/"bank.bin").read_bytes()[:1536+3072*k]
            text=ir(k,bank)
            elf,asm=h.target_obj(isa,text,a)
            pc,maps,size,rel=isa.image(elf,"probe")
            assert bank in b"".join(maps.values())
            hist=defaultdict(Counter)
            for r in rows:
                w=r[0]
                y,n=sim(pc,maps,(w,0))
                assert y==r[3+k]
                path="outside" if not LO<=w<LO+(1<<(23+k)) else ("hit" if y else "decline")+str((w-LO)>>23)
                hist[path][n]+=1
                r.append(n)
            label=mode+"-"+a
            files={label+".elf":elf,label+".s":asm.encode("ascii")}
            for name,b in files.items():
                (HERE/name).write_bytes(b)
            off,=struct.unpack_from("<I",elf,32)
            step,n=struct.unpack_from("<HH",elf,46)
            sec=[struct.unpack_from("<10I",elf,off+step*i) for i in range(n)]
            alloc=sum(x[5] for x in sec if x[2]&2)
            objs[label]={"paths":dict(hist),"alloc":alloc,"sections":size,"reloc":rel,"ir":digest(text.encode()),
                         "files":{n:digest(b) for n,b in files.items()}}
            print(label,alloc,{n:sorted(v) for n,v in hist.items()},flush=True)
    trace="".join(json.dumps(r,separators=(",",":"))+"\n" for r in rows).encode()
    (HERE/"trace.jsonl.gz").write_bytes(gzip.compress(trace,mtime=0))
    return {"driver":sha("trial.py"),"host":sha("host.json"),"helpers":pins,"objects":objs,
            "columns":host["columns"]+" rv_unit rv_both m0_unit m0_both","calls":len(rows)*4,
            "llvm":isa.llvm.llvm_version_info,"trace":sha("trace.jsonl.gz"),"plain":digest(trace)}


if __name__=="__main__":
    save("target.json",run())
    p=tool("embedded-step/price.py")
    p.sha=lambda n:sha(HERE.parent/"embedded-step/price.py") if n=="price.py" else sha(n)
    result=p.run()
    save("price.json",result)
    for k,v in result["cases"].items():
        print(k,{j:round(a["with_overlay"],6) for j,a in v["summary"].items()})
        for a,r in v["per_target"].items():
            print(a,[g["uniform_costs"] for g in r["bands"]])
