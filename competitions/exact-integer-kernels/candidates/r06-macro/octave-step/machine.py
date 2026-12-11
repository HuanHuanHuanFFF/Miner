"""Replay the guarded exp probe and the separate reduction-only diagnostic."""
from collections import Counter,defaultdict
import gzip
import json
import struct
from time import monotonic

from synth import HERE,ARCH,M,S,D,LO,digest,sha,parent,save


def ir(bank):
    head="""define dso_local i32 @probe(i32 %w) nounwind {
entry:
  %mag = and i32 %w, 2147483647
  %z = sub i32 %mag, 1065353216
  %inside = icmp ult i32 %z, 41943040
  br i1 %inside, label %body, label %out
body:
  %e = lshr i32 %z, 23
  %f = and i32 %w, 8388607
  %sig = or i32 %f, 8388608
  %x = shl i32 %sig, %e
  %mask = ashr i32 %w, 31
  %u0 = lshr i32 %x, 12
  %u1 = mul i32 %u0, 47274
  %u2 = add i32 %u1, 33554432
  %u = lshr i32 %u2, 26
  %k0 = xor i32 %u, %mask
  %k = sub i32 %k0, %mask
  %ku = mul i32 %u, 5814540
  %r0 = sub i32 %x, %ku
  %r = xor i32 %r0, %mask
  %h0 = mul i32 %k, 1047
  %h1 = and i32 %mask, 65536
  %h2 = add i32 %h0, %h1
  %h = sub i32 %h2, 32768
"""
    if bank:
        data=", ".join(f"i32 {x}" for x, in struct.iter_unpack("<I",bank))
        head=f"@bank = internal constant [180 x i32] [{data}], align 4\n"+head
        body="""  %j0 = ashr i32 %r, 16
  %j = add i32 %j0, 45
  %off = shl i32 %j, 1
  %row = getelementptr inbounds i32, ptr @bank, i32 %off
  %row1 = getelementptr inbounds i32, ptr %row, i32 1
  %H = load i32, ptr %row, align 4
  %B = load i32, ptr %row1, align 4
  %lo = and i32 %r, 65535
  %t = sub i32 %lo, 32768
  %half = trunc i32 %H to i16
  %a = sext i16 %half to i32
  %c = and i32 %B, 255
  %m = mul i32 %a, %t
  %s = ashr i32 %m, 16
  %v0 = add i32 %s, %c
  %v = mul i32 %v0, %t
  %drift = mul i32 %a, %h
  %d = ashr i32 %drift, 8
  %n = add i32 %d, %v
  %u3 = ashr i32 %n, 8
  %g = add i32 %B, %m
  %p = add i32 %g, %u3
  %test = and i32 %p, 14336
  %pass = icmp ne i32 %test, 0
  br i1 %pass, label %hit, label %out
hit:
  %q = shl i32 %k, 23
  %exp = add i32 %H, %q
  %mant = lshr i32 %p, 14
  %answer = add i32 %exp, %mant
"""
    else:
        # R and k determine h exactly. Pack them together for a separate
        # measurement of a usable phase, without charging an artificial table.
        body="""  %biased = add i32 %k, 127
  %q = shl i32 %biased, 23
  %answer = add i32 %q, %r
"""
    return head+body+"""  ret i32 %answer
out:
  ret i32 0
}
"""


def phase(w):
    if not LO<=w%S<LO+5*M:
        return 0
    x=(M+w%M)<<((w%S-LO)//M)
    k=((x//4096)*47274+2**25)//2**26
    rank=M*k+x-k*D
    return LO+(-1-rank if w>=S else rank)


def sections(obj):
    start,=struct.unpack_from("<I",obj,32)
    step,n,id=struct.unpack_from("<HHH",obj,46)
    sec=[struct.unpack_from("<10I",obj,start+step*i) for i in range(n)]
    q=sec[id]
    names=obj[q[4]:q[4]+q[5]]
    return {names[t[0]:].split(b"\0")[0].decode():t[5] for t in sec if t[2]&2 and t[5]}


def run():
    tic=monotonic()
    h,isa,sources=parent().helper("fused-coordinate/target.py").binding()
    host=json.loads((HERE/"host.json").read_bytes())
    assert all(sha(n)==z for n,z in host["files"].items())
    raw=gzip.decompress((HERE/"host.jsonl.gz").read_bytes())
    assert digest(raw)==host["plain"] and sha("host.jsonl.gz")==host["trace"]
    rows=list(map(json.loads,raw.splitlines()))
    table=(HERE/"bank.bin").read_bytes()
    assert digest(table)==json.loads((HERE/"design.json").read_bytes())["bin"]
    meta={}
    for a in ARCH:
        sim=getattr(isa,h.ARCH[a][3])
        for mode,bank in (("phase",b""),("complete",table)):
            label=mode+"-"+a
            text=ir(bank)
            obj,asm=h.target_obj(isa,text,a)
            pc,maps,size,rel=isa.image(obj,"probe")
            alloc=sections(obj)
            assert alloc.get(".rodata",0)==len(bank)
            hist=defaultdict(Counter)
            for row in rows:
                w=row[0]
                y,n=sim(pc,maps,(w,0))
                assert y==(row[3] if bank else phase(w)),(label,hex(w),hex(y),row[3])
                path=("hit" if y else "reject")+str(w>>31) if phase(w) else "out"
                hist[path][n]+=1
                row.append(n)
            files={label+".elf":obj,label+".s":asm.encode("ascii")}
            for name,b in files.items():
                (HERE/name).write_bytes(b)
            meta[label]={"ir":digest(text.encode()),"alloc":alloc,"reloc":rel,
                         "files":{n:digest(b) for n,b in files.items()},"paths":dict(hist)}
            print(label,alloc,{n:sorted(v) for n,v in hist.items()},flush=True)
    raw="".join(json.dumps(r,separators=(",",":"))+"\n" for r in rows).encode()
    (HERE/"trace.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    return {"driver":sha("machine.py"),"host":sha("host.json"),"helpers":sources,
            "llvm":isa.llvm.llvm_version_info,"objects":meta,"calls":len(rows)*4,
            "trace":sha("trace.jsonl.gz"),"plain":digest(raw),"elapsed":round(monotonic()-tic,3),
            "columns":host["columns"]+" rv_phase rv_complete m0_phase m0_complete"}


if __name__=="__main__":
    save("target.json",run())
