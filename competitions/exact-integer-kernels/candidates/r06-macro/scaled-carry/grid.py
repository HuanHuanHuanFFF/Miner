"""Source and independent rational audit of the fixed grid. No price data."""
from hashlib import sha256
from importlib import util
import gzip
import json
from pathlib import Path
import struct
import time

HERE = Path(__file__).resolve().parent
N, K, Q = 1<<23, 1024, 1<<32
LANES = ("exp+","exp-","sigmoid+","sigmoid-","tanh")
PINS = {"cold-engine/model.py":"15ee6ab70406d9e7b57ea46f52aa3c7a019c4d5251fc85e6d9473343cdf22645",
        "astra-front/audit.py":"15d1f3f9ae1c987d602d2b617cc7e02619e81d78474d385220228fa9cd406779"}


def dig(x):
    return sha256(x).hexdigest()


def sha(n):
    return dig((HERE/n).read_bytes())


def helper(n):
    p = HERE.parent/n
    assert sha(p) == PINS[n]
    spec = util.spec_from_file_location("grid_"+p.stem,p)
    m = util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def save(n,x):
    (HERE/n).write_bytes((json.dumps(x,indent=2)+"\n").encode("ascii"))


def jobs():
    for g in range(5):
        for e in range(-5,4):
            yield g,e,((127+e)<<23) | ((g&1)<<31)


def stride(g,e):
    return 4 if g == 4 else max(0,e+4)


def points():
    return [x+d for x in range(0,N,K) for d in (0,K-1)]


def parse(raw,verify=False):
    xs = points()
    audit = helper("astra-front/audit.py")
    it = struct.iter_unpack(f"<{len(xs)}I",raw)
    d = {}
    for (g,e,base),ys in zip(jobs(),it,strict=True):
        if verify:
            for w,y in zip(xs,ys):
                audit.verify(("exp","sigmoid","tanh")[g//2],base+w,y)
        d[g,e] = ys
    return d


def read_grid(verify=False):
    doc = json.loads((HERE/"grid.json").read_bytes())
    assert doc["plan"] == sha("PLAN.md") and doc["script"] == sha("grid.py")
    assert doc["gzip"] == sha("grid.u32le.gz")
    raw = gzip.decompress((HERE/"grid.u32le.gz").read_bytes())
    assert doc["raw"] == dig(raw) and len(raw) == 4*doc["count"]
    return parse(raw,verify)


def main():
    tic = time.monotonic()
    model = helper("cold-engine/model.py")
    xs = points()
    with model.oracle() as ref:
        raw = b"".join(struct.pack(f"<{len(xs)}I",*(ref[g//2](base+x) for x in xs))
                       for g,e,base in jobs())
    parse(raw,True)
    (HERE/"grid.u32le.gz").write_bytes(gzip.compress(raw,mtime=0))
    out = {"plan":sha("PLAN.md"),"script":sha("grid.py"),"helpers":PINS,
           "exact_c":model.REF,"order":"lane, e=-5..3, aligned 1024-word block, first and last",
           "lanes":LANES,"gzip":sha("grid.u32le.gz"),"raw":dig(raw),"count":len(raw)//4,
           "seconds":round(time.monotonic()-tic,3)}
    save("grid.json",out)
    print(out["count"],out["raw"],out["seconds"])


if __name__ == "__main__":
    main()
