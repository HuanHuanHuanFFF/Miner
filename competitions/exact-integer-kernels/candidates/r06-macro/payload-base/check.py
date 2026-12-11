from collections import Counter
from contextlib import contextmanager
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import platform
import subprocess as sp
from tempfile import TemporaryDirectory
from time import monotonic

from synth import HERE, FN, ARCH, N, S, START, helper, encode, make, digest, sha, save


def verify_table():
    doc=json.loads((HERE/"design.json").read_bytes())
    assert doc["generator"]==sha("synth.py") and doc["freeze"]==sha("PLAN.md")
    table,rows=make()
    raw,c=encode(table)
    assert digest(raw)==doc["table"]==sha("bank.bin")
    assert digest(c)==doc["inc"]==sha("bank.inc")
    assert rows==doc["rows"]
    return rows


@contextmanager
def native(h):
    import _ctypes
    assert all(sha(h.KIT/n)==v for n,v in h.REF.items())
    code=(HERE/"core.c").read_bytes().replace(b"/* TABLE */",(HERE/"bank.inc").read_bytes())
    code+=b"\n"+(HERE/"driver.c").read_bytes()
    with TemporaryDirectory(dir=HERE) as tmp:
        p=Path(tmp)
        dll=p/("code.dll" if os.name=="nt" else "code.so")
        (p/"host.c").write_bytes(code)
        sp.run(["gcc",*h.FLAGS,"-include",str(h.KIT/"eik.h"),"host.c",str(h.KIT/"template.c"),
                "-o",str(dll)],cwd=p,check=True,timeout=45,
               env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),tmp))
        lib=ct.CDLL(str(dll))
        try:
            u=ct.c_uint32
            for k in ("closed","probe","population",*("eik_"+n for n in FN)):
                v=getattr(lib,k)
                v.argtypes=([u,u,ct.POINTER(u)] if k=="population" else [u] if k.startswith("eik_") else [u]*3)
                v.restype=u
            yield lib,digest(code)
        finally:
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(lib._handle)


def run():
    start=monotonic()
    h=helper("fused-coordinate/test.py")
    history,meta=h.dev()
    rows=verify_table()
    pp={}
    calls={(f,w) for f,n in enumerate(FN) for w in history[ARCH[0],f]}
    grid=set(calls)
    for row in rows:
        f,w=FN.index(row["fn"]),int(row["w"],16)
        # All cell ends, midpoints and natural low-limb switch words, plus
        # a deterministic near-uniform subset of every cell.
        for i in (*range(0,N,1021),0,1,2,N-1,N-2,N//2-1,N//2,N//2+1):
            calls.add((f,w+i))
        for j in range(16):
            for l in (-1,0,1):
                calls.add((f,w+(j<<14)+l))
        calls.add((f,w+N))
    trace=[]
    with native(h) as (lib,src):
        totals=Counter()
        for row in rows:
            f,w=FN.index(row["fn"]),int(row["w"],16)
            count=(ct.c_uint32*4)()
            bad=lib.population(w,f,count)
            assert bad==0 and sum(count)==N
            assert (row["reason"]=="active")==(count[0]<N)
            pp[f"{FN[f]}:{w:08x}"]=list(count)
            totals.update(dict(enumerate(count)))
        for f,w in sorted(calls):
            ref=getattr(lib,"eik_"+FN[f])(w)
            vals=[lib.probe(w,f,k) for k in (0,1)]
            assert all(v in (0,ref) for v in vals)
            seen=(f,w) in grid
            if seen:
                assert all(ref==history[a,f][w][0] for a in ARCH)
            assert all(lib.closed(w,f,k)==ref for k in (0,1))
            trace.append([f,w,seen,ref,*vals])
    raw="".join(json.dumps(t,separators=(",",":"))+"\n" for t in trace).encode()
    (HERE/"host.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    rec={"sources":{n:sha(n) for n in ("core.c","driver.c","check.py","design.json")},
         "test_tu":src,"kit":h.REF,"flags":h.FLAGS,"gcc":sp.check_output(["gcc","--version"]).decode().splitlines()[0],
         "python":platform.python_version(),"grid":meta["raw_sha256"],"development":len(grid),"words":len(calls),
         "fallback_calls":[sum(not r[k] for r in trace) for k in (4,5)],"wrong":0,
         "columns":"f w dev reference full split","raw":digest(raw),"trace":sha("host.jsonl.gz"),
         "population_columns":"neither full_only split_only both",
         "enumerated":sum(totals.values()),"totals":[totals[i] for i in range(4)],
         "per_row":pp,"seconds":round(monotonic()-start,3)}
    save("host.json",rec)
    print(rec["words"],rec["fallback_calls"],rec["totals"],rec["seconds"])


if __name__=="__main__":
    run()
