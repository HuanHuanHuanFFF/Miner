"""Native raw, seams, transitions and fixed independent strata, including real declines."""
from collections import Counter
from contextlib import contextmanager
import ctypes as ct
import gzip
from importlib import util
import json
import os
from pathlib import Path
import platform
import subprocess as sp
from tempfile import TemporaryDirectory
from time import monotonic
from zipfile import ZipFile

from design import HERE, N, LO, Q, S, sha, dig, make, encode, save

KIT = HERE.parents[4]/".runtime/eik-r01"
DEV = HERE.parents[1]/"r05-resume/measurement/artifact-48755072668.zip"
REF = {"eik.h":"a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca",
       "template.c":"3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"}
FN = ("exp","sigmoid","tanh")
ISA = ("rv32im","thumbv6m")
FLAGS = ["-std=c11","-O2","-ffreestanding","-fno-builtin","-fPIC","-shared",
         "-fsanitize=undefined","-fsanitize-undefined-trap-on-error"]


def dev():
    assert sha(DEV) == "23fca8599904704734047723a341e658d65b3854d9b1a923ad7e14457e43c1df"
    with ZipFile(DEV) as z:
        m,b = (z.read("r05-public-portfolio"+k) for k in (".json",".jsonl.gz"))
    meta = json.loads(m)
    assert dig(b)==meta["raw_sha256"] and meta["source_sha256"]["50"]=="88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
    d = {(a,f):{} for a in ISA for f in range(3)}
    for a,n,w,y,c in map(json.loads,gzip.decompress(b).splitlines()):
        d[a,FN.index(n)][int(w,16)] = int(y,16),c["50"]
    assert all(len(x)==6728 for x in d.values())
    return d,meta


@contextmanager
def native():
    import _ctypes
    assert all(sha(KIT/n) == h for n,h in REF.items())
    with TemporaryDirectory(dir=HERE) as tmp:
        p = Path(tmp)
        dll = p/("fc.dll" if os.name=="nt" else "fc.so")
        b = (HERE/"core.c").read_bytes().replace(b"/* TABLE */",(HERE/"bank.inc").read_bytes())
        (p/"fc.c").write_bytes(b)
        sp.run(["gcc",*FLAGS,"-include",str(KIT/"eik.h"),"fc.c",str(KIT/"template.c"),"-o",str(dll)],
               cwd=p,env=os.environ | dict.fromkeys(("TMP","TEMP","TMPDIR"),tmp),timeout=35,check=True)
        lib = ct.CDLL(str(dll))
        try:
            for name,k in [("fused",3),("closed",2)]+[("eik_"+n,1) for n in FN]:
                fn = getattr(lib,name)
                fn.argtypes = [ct.c_uint32]*k
                fn.restype = ct.c_uint32
            yield lib,dig(b)
        finally:
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(lib._handle)


def edges(tab):
    for s in (0,S):
        for j,(a,b) in enumerate(tab["he"][128*(s>>31):128*(s>>31)+128]):
            first = (LO+(j<<19))|s
            a = (a&65535)-((a&32768)<<1)
            p0 = (a*first+b)%Q
            p1 = p0+((1<<19)-1)*a
            assert 0<p1<Q
            for i in (0,1,(1<<18),(1<<19)-2,(1<<19)-1):
                yield 0,first+i
            for k in range((min(p0,p1)>>26)+1,(max(p0,p1)>>26)+1):
                i = ((k<<26)-p0)//a
                for v in range(i-1,i+3):
                    if 0 <= v < 1<<19:
                        yield 0,first+v
        for f in (1,2):
            for j in range(1,257):
                e = j.bit_length()-1
                t = ((122+e-(f==2))<<23)+((j-(1<<e))<<(23-e))
                for k in (-1,0,1):
                    yield f,(t+k)|s
        for f in range(3):
            for end in (LO,LO+N*(8-(f==2))):
                for i in (-1,0,1):
                    yield f,(end+i)|s


def check():
    tic = monotonic()
    doc = json.loads((HERE/"design.json").read_bytes())
    assert sha("design.py")==doc["generator"] and sha("PLAN.md")==doc["plan"]
    tab,stats = make()
    assert all(doc[k]==v for k,v in stats.items())
    raw,inc = encode(tab)
    assert dig(raw)==doc["bank_hash"]==sha("bank.bin") and dig(inc)==doc["inc_hash"]==sha("bank.inc")
    d,meta = dev()
    grid = {(f,w) for f in range(3) for w in d[ISA[0],f]}
    calls = grid|set(edges(tab))
    rec = []
    counts = Counter()
    with native() as (lib,src):
        for f,w in sorted(calls):
            y = getattr(lib,"eik_"+FN[f])(w)
            a,v,b,g = [lib.fused(w,f,i) for i in (1,2,3,4)]
            assert lib.closed(w,f)==y and (not b or g==b==y), (f,hex(w),hex(a),hex(v),hex(y),hex(b))
            assert bool(a)==(LO<=w%S<LO+(8-(f==2))*N)
            if (f,w) in grid:
                assert y == d[ISA[0],f][w][0] == d[ISA[1],f][w][0]
            group = "hit" if b else "mid" if v else "seam" if a else "outside"
            if group=="seam":
                assert f!=0 and a>>24==35
            key = ("dev" if (f,w) in grid else "edges")+":"+FN[f]+":"
            counts[key+group] += 1
            if g and g!=y:
                assert not b
                counts[key+"wrong_unguarded"] += 1
            rec.append([f,w,(f,w) in grid,group,y,a,v,b,g])
    b = "".join(json.dumps(row,separators=(",",":"))+"\n" for row in rec).encode()
    (HERE/"host.jsonl.gz").write_bytes(gzip.compress(b,mtime=0))
    out = {"design":sha("design.json"),"kernel":sha("core.c"),"driver":sha("test.py"),
           "compiled":src,"oracle":REF,"gcc":sp.check_output(["gcc","--version"]).decode().splitlines()[0],
           "flags":FLAGS,"python":platform.python_version(),"dev_grid":meta["raw_sha256"],
           "archive":sha(DEV),"trace":sha("host.jsonl.gz"),"plain":dig(b),
           "columns":"fn w dev stage exact phase v accepted unchecked",
           "words":len(rec),"grid":len(grid),"actual_host_fallback":sum(not r[7] for r in rec),
           "counts":dict(sorted(counts.items())),"wrong":0,"seconds":round(monotonic()-tic,3)}
    save("host.json",out)
    print(len(rec),out["actual_host_fallback"],out["seconds"],out["counts"])


if __name__=="__main__":
    check()
