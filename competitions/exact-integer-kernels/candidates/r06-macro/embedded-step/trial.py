"""Natural population, pinned reference differential; two integer-only target objects."""
from collections import Counter,defaultdict
import ctypes as ct
from contextlib import contextmanager
import gzip
import json
import os
from pathlib import Path
import struct
import subprocess as sp
from tempfile import TemporaryDirectory
from time import monotonic

from synth import HERE,LO,MODES,ARCH,S,parent,sha,save,build,digest


@contextmanager
def native(h):
    import _ctypes
    assert all(sha(h.KIT/n)==v for n,v in h.REF.items())
    b=(HERE/"core.c").read_bytes().replace(b"/* TABLE */",(HERE/"bank.inc").read_bytes())
    b+=b"\n"+(HERE/"test.c").read_bytes()
    with TemporaryDirectory(dir=HERE) as tmp:
        path=Path(tmp)
        lib=path/("exp.dll" if os.name=="nt" else "exp.so")
        sp.run(["gcc",*h.FLAGS,"-include",str(h.KIT/"eik.h"),"-x","c","-",str(h.KIT/"template.c"),
                "-o",str(lib)],input=b,cwd=path,check=True,timeout=30,
               env=os.environ | dict.fromkeys(("TMP","TEMP","TMPDIR"),tmp))
        dll=ct.CDLL(str(lib))
        try:
            u=ct.c_uint32
            for sym,sig in (("sweep",[u,u,ct.POINTER(u)]),("probe",[u,u]),("close_exp",[u,u]),("eik_exp",[u])):
                f=getattr(dll,sym)
                f.argtypes=sig
                f.restype=u
            yield dll,digest(b)
        finally:
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(dll._handle)


def host_run():
    tic=monotonic()
    h=parent().helper("fused-coordinate/test.py")
    ds,meta=h.dev()
    grid=set(ds[ARCH[0],0])
    calls=grid.copy()
    data,text,proof=build()
    doc=json.loads((HERE/"design.json").read_bytes())
    assert doc["driver"]==sha("synth.py") and doc["plan"]==sha("PLAN.md")
    assert sha("bank.inc")==doc["source"]==digest(text) and sha("bank.bin")==doc["table"]==digest(data)
    assert doc["rows"]==proof
    rows=[]
    hits=[]
    with native(h) as (dll,tu):
        for r in proof:
            w=r["first"]
            n=1<<(16-(w>=0xc0000000))
            state=(ct.c_uint32*3)()
            assert dll.sweep(w,n,state)==0
            assert (state[0]>0)==(r["kind"]=="live")
            hits.append(state[0])
            calls.update(w+j for j in range(0,n,521))
            calls.update(t+d for t in [w,w+n//2,w+n,state[1],state[2]] if t for d in (-1,0,1))
        for w in sorted(calls):
            v=dll.eik_exp(w)
            got=[dll.probe(w,i) for i in (0,1)]
            assert all(x in (0,v) for x in got) and all(dll.close_exp(w,i)==v for i in (0,1))
            if w in grid:
                assert all(ds[a,0][w][0]==v for a in ARCH)
            rows.append([w,w in grid,v,*got])
    raw="".join(json.dumps(r,separators=(",",":"))+"\n" for r in rows).encode()
    (HERE/"host.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    report={"driver":sha("trial.py"),"design":sha("design.json"),"kernel":sha("core.c"),"test":sha("test.c"),
            "tu":tu,"references":h.REF,"flags":h.FLAGS,"compiler":sp.check_output(["gcc","--version"]).decode().splitlines()[0],
            "dev":meta["raw_sha256"],"grid":len(grid),"words":len(rows),"oracle_diff":0,
            "template_calls_on_declines":[sum(not r[3+j] for r in rows) for j in range(2)],
            "population":1<<24,"hits_e0_e1":[sum(hits[:128]),sum(hits[128:])],"per_row":hits,
            "trace":sha("host.jsonl.gz"),"plain":digest(raw),"columns":"w dev exact unit axis",
            "seconds":round(monotonic()-tic,3)}
    save("host.json",report)
    print(report["hits_e0_e1"],report["words"],report["template_calls_on_declines"],flush=True)


def ir(axis,table):
    buf=", ".join(f"i32 {x}" for x, in struct.iter_unpack("<I",table))
    a=f"@bank = internal constant [{len(table)//4} x i32] [{buf}], align 4"
    head="""define dso_local i32 @probe(i32 %w) nounwind {
entry:
  %q = sub i32 %w, 3212836864
  %ok = icmp ult i32 %q, LIMIT
  br i1 %ok, label %body, label %out
body:
""".replace("LIMIT",str(1<<(23+axis)))
    norm="""  %ge = icmp uge i32 %q, 8388608
  %p0 = shl i32 %q, 1
  %p1 = sub i32 %p0, 8388608
  %z = select i1 %ge, i32 %p1, i32 %q
""" if axis else "  %z = add i32 %q, 0\n"
    arithmetic="""  %index = lshr i32 %z, 16
  %offset = shl i32 %index, 1
  %row = getelementptr inbounds i32, ptr @bank, i32 %offset
  %row1 = getelementptr inbounds i32, ptr %row, i32 1
  %H = load i32, ptr %row, align 4
  %B = load i32, ptr %row1, align 4
  %half = trunc i32 %H to i16
  %a = sext i16 %half to i32
  %c = and i32 %B, 255
  %lo = and i32 %z, 65535
  %t = sub i32 %lo, 32768
  %m = mul i32 %a, %t
  %u = ashr i32 %m, 16
  %d = sub i32 %c, %u
  %n = mul i32 %d, %t
  %v = ashr i32 %n, 8
  %s = add i32 %B, %m
  %p = add i32 %s, %v
  %test = and i32 %p, 14336
  %pass = icmp ne i32 %test, 0
  br i1 %pass, label %accept, label %out
accept:
  %delta = lshr i32 %p, 14
  %value = add i32 %H, %delta
  ret i32 %value
out:
  ret i32 0
}
"""
    return a+"\n"+head+norm+arithmetic


def objects():
    tic=monotonic()
    h,isa,sources=parent().helper("fused-coordinate/target.py").binding()
    data=json.loads((HERE/"host.json").read_bytes())
    raw=gzip.decompress((HERE/"host.jsonl.gz").read_bytes())
    assert data["driver"]==sha("trial.py") and digest(raw)==data["plain"]
    assert data["trace"]==sha("host.jsonl.gz")
    rows=list(map(json.loads,raw.splitlines()))
    banks=(HERE/"bank.bin").read_bytes()
    meta={}
    for a in ARCH:
        execute=getattr(isa,h.ARCH[a][3])
        for k,mode in enumerate(MODES):
            bank=banks[:1024+2048*k]
            text=ir(k,bank)
            assert int("bf800000",16)==3212836864
            obj,asm=h.target_obj(isa,text,a)
            pc,maps,size,rel=isa.image(obj,"probe")
            assert bank in b"".join(maps.values())
            hist=defaultdict(Counter)
            for r in rows:
                w=r[0]
                y,n=execute(pc,maps,(w,0))
                assert y==r[3+k],(a,mode,hex(w),y,r[3+k])
                stage="outside"
                if LO<=w<LO+(1<<(23+k)):
                    stage=("hit" if y else "decline")+str((w-LO)>>23)
                hist[stage][n]+=1
                r.append(n)
            label=mode+"-"+a
            files={label+".elf":obj,label+".s":asm.encode("ascii")}
            for name,b in files.items():
                (HERE/name).write_bytes(b)
            # Account for all allocated sections, including ARM exidx when present.
            start,=struct.unpack_from("<I",obj,32)
            step,n=struct.unpack_from("<HH",obj,46)
            sections=[struct.unpack_from("<10I",obj,start+step*i) for i in range(n)]
            alloc=sum(x[5] for x in sections if x[2]&2)
            meta[label]={"sections":size,"alloc":alloc,"reloc":rel,"ir":digest(text.encode()),
                         "files":{n:digest(b) for n,b in files.items()},"paths":dict(hist)}
            print(label,alloc,{s:sorted(v) for s,v in hist.items()},flush=True)
    raw="".join(json.dumps(r,separators=(",",":"))+"\n" for r in rows).encode()
    (HERE/"trace.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    save("target.json",{"driver":sha("trial.py"),"host":sha("host.json"),"bindings":sources,
                        "llvm":isa.llvm.llvm_version_info,"objects":meta,"calls":len(rows)*4,
                        "trace":sha("trace.jsonl.gz"),"plain":digest(raw),
                        "columns":data["columns"]+" rv_unit rv_axis m0_unit m0_axis",
                        "seconds":round(monotonic()-tic,3)})


if __name__=="__main__":
    host_run()
    objects()
