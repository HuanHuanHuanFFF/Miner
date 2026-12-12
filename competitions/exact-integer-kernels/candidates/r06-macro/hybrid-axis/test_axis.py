"""Whole signed region. The two historical controls have 384 independent exact fingerprints."""
import _ctypes
from collections import Counter,defaultdict
import ctypes as ct
from fractions import Fraction as F
import gzip
import json
import os
from pathlib import Path
import subprocess as sp
import struct
import sys
from tempfile import TemporaryDirectory
from time import monotonic

from synth import HERE,LO,S,M,ARCH,digest,sha,save,module

L=1<<17


def seed(w,q):
    step=F(2)**((w>>23&255)-127)/M
    lo,hi=q.fx(-step*(M+w%M))
    u,v=q.fx(-step)
    e=next(j for j in range(-10,0) if F(2)**j<=lo<F(2)**(j+1))
    assert hi<F(2)**(e+1)
    a=int(lo*(1<<(79-e)))
    b=int((1-u)*(1<<79))
    assert a==int(hi*(1<<(79-e))) and b==int((1-v)*(1<<79))
    return e,a>>64,a%(1<<64),b


def host():
    start=monotonic()
    h=module("embedded-step/synth.py").parent().helper("fused-coordinate/test.py")
    old=sys.modules["synth"]
    try:
        sys.modules["synth"]=module("octave-step/synth.py")
        q79=module("octave-step/check.py")
    finally:
        sys.modules["synth"]=old
    previous={}
    pins={"telescoping-axis/host.json":"45eae56d9cad7b9dfad24ad5d4d24af7df0b9e58b14ab9e3126df188a6223746",
          "embedded-step/full.json":"331c280281797607aea6adf83af589c948caede7701518c85a2a7e4d2320f533"}
    for n,v in pins.items():
        p=HERE.parent/n
        assert sha(p)==v
        for r in json.loads(p.read_bytes())["groups"]:
            previous[int(r[0],16) if type(r[0])==str else r[0]]=r[-1]
    assert len(previous)==384
    d=json.loads((HERE/"design.json").read_bytes())
    assert sha("synth.py")==d["driver"] and sha("PLAN.md")==d["plan"] and sha("bank.inc")==d["inc"]
    assert all(sha(h.KIT/n)==z for n,z in h.REF.items())
    dev,meta=h.dev()
    grid=set(dev[ARCH[0],0])
    calls=grid.copy()
    driver=HERE.parent/"octave-step/check.c"
    assert sha(driver)=="2e1da64b71b1e356a91d73e9abd8e4d59e0cee588e28fce599eecb14492df552"
    src=(HERE/"core.c").read_bytes().replace(b"/* TABLE */",(HERE/"bank.inc").read_bytes())
    src+=b"\n#define octave(w) hybrid(w)\n"+driver.read_bytes()
    rows=[]
    groups=[]
    with TemporaryDirectory(dir=HERE) as tmp:
        p=Path(tmp)
        lib=p/("probe.dll" if os.name=="nt" else "probe.so")
        sp.run(["gcc",*h.FLAGS,"-include",str(h.KIT/"eik.h"),"-x","c","-",str(h.KIT/"template.c"),
                "-o",str(lib)],input=src,cwd=p,check=True,timeout=36,
               env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),tmp))
        dll=ct.CDLL(str(lib))
        try:
            u=ct.c_uint32
            P=ct.POINTER(u)
            for sym in ("probe","eik_exp","closed","group"):
                fn=getattr(dll,sym)
                fn.restype=u
                fn.argtypes=[u,ct.c_int32,u,ct.c_uint64,ct.c_uint64,P,P] if sym=="group" else [u]
            values=(u*L)()
            for i in range(448):
                w=LO+i*L
                stats=(u*3)()
                err=dll.group(w,*seed(w,q79),values,stats)
                assert not err and stats[0]+stats[1]==L,(hex(w),err)
                fingerprint=digest(bytes(values))
                if w in previous:
                    assert fingerprint==previous.pop(w)
                groups.append([w,stats[0],stats[1],fingerprint])
                for j in (0,L//2,L-1):
                    assert dll.eik_exp(w+j)==values[j]
                calls.update(w+j for j in range(0,L,3539))
            assert not previous
            for r in d["rows"]:
                n=1<<(16-r["e"])
                calls.update(r["first"]+i+j for j in range(-2,3) for i in (0,n//2,n))
            for w in sorted(calls):
                ref=dll.eik_exp(w)
                v=dll.probe(w)
                assert v in (0,ref) and dll.closed(w)==ref
                if w in grid:
                    assert all(dev[a,0][w][0]==ref for a in ARCH)
                rows.append([w,w in grid,ref,v])
        finally:
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(dll._handle)
    raw="".join(json.dumps(r,separators=(",",":"))+"\n" for r in rows).encode()
    (HERE/"host.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    summary=[sum(r[2] for r in groups[i:i+64]) for i in range(0,448,64)]
    return {"driver":sha("test_axis.py"),"core":sha("core.c"),"design":sha("design.json"),"source":digest(src),
            "prior":pins,"oracle":sha(driver),"flags":h.FLAGS,"gcc":sp.check_output(["gcc","--version"]).decode().splitlines()[0],
            "references":h.REF,"history":meta["raw_sha256"],"columns":"w dev truth accepted",
            "trace":sha("host.jsonl.gz"),"plain":digest(raw),"census":7*M,"hits":summary,
            "matched":384,"wrong":0,"probes":len(rows),"fallback":sum(not r[3] for r in rows),
            "elapsed":round(monotonic()-start,3),"groups":groups}


def ir(table):
    vals=", ".join(f"i32 {v}" for v, in struct.iter_unpack("<I",table))
    return f"@bank = internal constant [1536 x i32] [{vals}], align 4\n"+"""define dso_local i32 @probe(i32 %w) nounwind {
entry:
  %d = sub i32 TOP, %w
  %q = lshr i32 %d, 23
  %ok = icmp ult i32 %q, 7
  br i1 %ok, label %body, label %out
body:
  %upper = shl i32 %w, 8
  %frac = or i32 %upper, 2147483648
  %k = add i32 %q, 7
  %x = lshr i32 %frac, %k
  %index = lshr i32 %x, 16
  %off = mul i32 %index, 3
  %r = getelementptr inbounds i32, ptr @bank, i32 %off
  %r1 = getelementptr inbounds i32, ptr %r, i32 1
  %r2 = getelementptr inbounds i32, ptr %r, i32 2
  %lo = and i32 %x, 65535
  %t = sub i32 %lo, 32768
  %a = load i32, ptr %r, align 4
  %b = load i32, ptr %r1, align 4
  %m = mul i32 %a, %w
  %u = add i32 %b, %m
  %hi = ashr i32 %u, 16
  %c = mul nsw i32 %hi, %t
  %v = ashr i32 %c, 8
  %p = sub nsw i32 %u, %v
  %mask = and i32 %p, 14336
  %hit = icmp ne i32 %mask, 0
  br i1 %hit, label %yes, label %out
yes:
  %h = load i32, ptr %r2, align 4
  %delta = ashr i32 %p, 14
  %y = add i32 %h, %delta
  ret i32 %y
out:
  ret i32 0
}
""".replace("TOP",str(LO+7*M-1))


def target():
    h,isa,pins=module("embedded-step/synth.py").parent().helper("fused-coordinate/target.py").binding()
    raw=gzip.decompress((HERE/"host.jsonl.gz").read_bytes())
    doc=json.loads((HERE/"host.json").read_bytes())
    assert sha("test_axis.py")==doc["driver"] and digest(raw)==doc["plain"] and sha("host.jsonl.gz")==doc["trace"]
    rows=list(map(json.loads,raw.splitlines()))
    data=(HERE/"bank.bin").read_bytes()
    assert digest(data)==json.loads((HERE/"design.json").read_bytes())["bin"]
    src=ir(data)
    objects={}
    for a in ARCH:
        obj,asm=h.target_obj(isa,src,a)
        pc,maps,sizes,rel=isa.image(obj,"probe")
        assert data in b"".join(maps.values())
        sim=getattr(isa,h.ARCH[a][3])
        hist=defaultdict(Counter)
        for r in rows:
            w=r[0]
            x,n=sim(pc,maps,(w,0))
            assert x==r[3]
            r.append(n)
            hist["hit" if x else "reject" if LO<=w<LO+7*M else "out"][n]+=1
        off,=struct.unpack_from("<I",obj,32)
        step,n=struct.unpack_from("<HH",obj,46)
        sec=[struct.unpack_from("<10I",obj,off+i*step) for i in range(n)]
        alloc=sum(x[5] for x in sec if x[2]&2)
        files={a+".elf":obj,a+".s":asm.encode("ascii")}
        for name,b in files.items():
            (HERE/name).write_bytes(b)
        objects[a]={"alloc":alloc,"sections":sizes,"reloc":rel,"paths":dict(hist),
                    "files":{name:digest(b) for name,b in files.items()}}
        print(a,alloc,dict(hist))
    raw="".join(json.dumps(r,separators=(",",":"))+"\n" for r in rows).encode()
    (HERE/"trace.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    return {"driver":sha("test_axis.py"),"host":sha("host.json"),"ir":digest(src.encode()),"pins":pins,
            "llvm":isa.llvm.llvm_version_info,"objects":objects,"calls":len(rows)*2,"trace":sha("trace.jsonl.gz"),
            "plain":digest(raw),"columns":doc["columns"]+" rv m0"}


if __name__=="__main__":
    d=host()
    save("host.json",d)
    print(d["hits"],sum(d["hits"]),d["probes"],flush=True)
    save("target.json",target())
