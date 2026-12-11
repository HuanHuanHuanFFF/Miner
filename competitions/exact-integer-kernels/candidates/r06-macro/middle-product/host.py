"""Cross-check both representations on every input in their advertised binade."""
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

from models import HERE,LO,N,S,MODES,FN,ARCH,parent,sha,save,digest,build,render


@contextmanager
def native(h):
    import _ctypes
    assert all(sha(h.KIT/k)==v for k,v in h.REF.items())
    bank=b"".join((HERE/(n+".inc")).read_bytes() for n in MODES)
    code=(HERE/"core.c").read_bytes().replace(b"/* TABLE */",bank)+b"\n"+(HERE/"host.c").read_bytes()
    with TemporaryDirectory(dir=HERE) as tmp:
        p=Path(tmp)
        lib=p/("probe.dll" if os.name=="nt" else "probe.so")
        sp.run(["gcc",*h.FLAGS,"-include",str(h.KIT/"eik.h"),"-x","c","-",str(h.KIT/"template.c"),
               "-o",str(lib)],input=code,cwd=p,timeout=35,check=True,
               env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),tmp))
        dll=ct.CDLL(str(lib))
        try:
            u=ct.c_uint32
            for n in ("probe","closed","volume",*("eik_"+f for f in FN)):
                call=getattr(dll,n)
                call.restype=u
                call.argtypes=[u] if n.startswith("eik_") else [u,u,ct.POINTER(u) if n=="volume" else u]
            yield dll,digest(code)
        finally:
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(dll._handle)


def main():
    start=monotonic()
    x=parent()
    h=x.helper("fused-coordinate/test.py")
    d=json.loads((HERE/"design.json").read_bytes())
    assert sha("models.py")==d["driver"] and sha("PLAN.md")==d["plan"]
    proof,tables=build()
    assert proof==d["rows"] and all(sha(n)==v for n,v in d["files"].items())
    for k,n in enumerate(MODES):
        assert render(tables[k],k)==tuple((HERE/(n+suffix)).read_bytes() for suffix in (".bin",".inc"))
    grid,meta=h.dev()
    dev={(f,w) for a,f in grid if a==ARCH[0] for w in grid[a,f]}
    checks=dev.copy()
    volume={}
    total=Counter()
    with native(h) as (dll,src):
        for r in proof:
            f,w=r["f"],r["w"]
            checks.update((f,w+j) for j in (-1,0,1,N//2-1,N//2,N//2+1,N-2,N-1,N))
            checks.update((f,w+j) for j in range(0,N,1913))
            counts=(ct.c_uint32*4)()
            error=dll.volume(w,f,counts)
            assert error==0 and sum(counts)==N,(f,hex(w),hex(error))
            volume[f"{FN[f]}:{w:08x}"]=list(counts)
            total.update(dict(enumerate(counts)))
            if r["status"][0]=="seam":
                assert counts[0]==N
            else:
                assert counts[3]>0
                # Select one true guard hit and one live result from the
                # first 8192 offsets of each mode, without using score inputs.
                for k in (0,1):
                    found=set()
                    for j in range(8192):
                        tag=bool(dll.probe(w+j,f,k))
                        if tag not in found:
                            checks.add((f,w+j))
                            found.add(tag)
                        if len(found)==2:
                            break
                    assert len(found)==2,(FN[f],hex(w),k)
        trace=[]
        for f,w in sorted(checks):
            y=getattr(dll,"eik_"+FN[f])(w)
            v=[dll.probe(w,f,k) for k in (0,1)]
            assert all(t in (0,y) for t in v),(f,hex(w),hex(y),list(map(hex,v)))
            assert all(dll.closed(w,f,k)==y for k in (0,1))
            seen=(f,w) in dev
            if seen:
                assert all(grid[a,f][w][0]==y for a in ARCH)
            trace.append([f,w,seen,y,*v])
    raw="".join(json.dumps(r,separators=(",",":"))+"\n" for r in trace).encode()
    (HERE/"host.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    stat={"driver":sha("host.py"),"kernel":sha("core.c"),"test":sha("host.c"),"design":sha("design.json"),
          "source":src,"refs":h.REF,"grid":meta["raw_sha256"],"flags":h.FLAGS,"machine":platform.platform(),
          "gcc":sp.check_output(["gcc","--version"]).decode().splitlines()[0],
          "columns":"f w dev ref four three","probes":len(trace),"wrong":0,
          "host_ref_fallback":[sum(not r[j] for r in trace) for j in (4,5)],
          "plain":digest(raw),"trace":sha("host.jsonl.gz"),
          "scope":"all words: neither / four only / three only / agreed; compare exact-c on probes",
          "total":[total[i] for i in range(4)],"rows":volume,"seconds":round(monotonic()-start,3)}
    save("host.json",stat)
    print(stat["total"],stat["probes"],stat["host_ref_fallback"],stat["seconds"])


if __name__=="__main__":
    main()
