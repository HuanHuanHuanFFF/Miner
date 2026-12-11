"""Lower bound for dyadic, arbitrary-depth signed high chains ending in one full product."""
from collections import Counter
from hashlib import sha256
from importlib import util
from itertools import combinations
from math import lcm, prod
from pathlib import Path
import gzip
import json
import struct
import time

HERE = Path(__file__).resolve().parent
Q, STRIDE, ROOT = 1<<32, 1<<12, 1<<23
LANES = ("exp+", "exp-", "sigmoid+", "sigmoid-", "tanh")
PINS = {"cold-engine/model.py":"15ee6ab70406d9e7b57ea46f52aa3c7a019c4d5251fc85e6d9473343cdf22645",
        "astra-front/audit.py":"15d1f3f9ae1c987d602d2b617cc7e02619e81d78474d385220228fa9cd406779"}


def digest(b):
    return sha256(b).hexdigest()


def load(n):
    f = HERE.parent/n
    assert digest(f.read_bytes()) == PINS[n]
    s = util.spec_from_file_location(f.stem,f)
    m = util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def positions(start,width):
    return [*range(start,start+width,STRIDE)] + ([ROOT-1] if start+width == ROOT else [])


def ranks():
    model = load("cold-engine/model.py")
    words = positions(0,ROOT)
    raw = bytearray()
    with model.oracle() as ref:
        for g in range(5):
            for e in range(-5,4):
                w = ((127+e)<<23) | ((g & 1)<<31)
                raw += struct.pack("<"+"I"*len(words),*(ref[g//2](w+x) for x in words))
    return bytes(raw),model.REF


def parse(raw,verify):
    audit = load("astra-front/audit.py")
    words = positions(0,ROOT)
    stream = iter(struct.iter_unpack("<"+"I"*len(words),raw))
    out = {}
    for g in range(5):
        for e in range(-5,4):
            w = ((127+e)<<23) | ((g & 1)<<31)
            data = dict(zip(words,next(stream),strict=True))
            if verify:
                for x,y in data.items():
                    audit.verify(("exp","sigmoid","tanh")[g//2],w+x,y)
            out[g,e] = data
    assert next(stream,None) is None
    return out


def evidence(t,y,n):
    """Return a witness excluding all orders, or the highest eliminated order."""
    if len(t) <= 2:
        return 0, []
    b = y[t.index(0)]
    rates = [(abs(u), (v-b)*(1 if u>0 else -1),u) for u,v in zip(t,y) if u]
    # |delta/t - s| < 1/2 + 1/|t|.  Closed relaxation with integer s.
    def lo(r):
        x,z,_ = r
        return -((x+2-2*z)//(2*x))
    def hi(r):
        x,z,_ = r
        return (x+2+2*z)//(2*x)
    l,h = max(rates,key=lo),min(rates,key=hi)
    if lo(l) > hi(h):
        return 9, ["integer",l[2],h[2]]
    # For the order-free jump test we need only a few, fixed pair proposals.
    keys = {k*(len(rates)-1)//16 for k in range(17)}
    for (x,a,t0),(z,c,t1) in combinations([rates[k] for k in sorted(keys)],2):
        gap = abs(a*z-c*x)-x-z
        if gap>0 and gap*(n-min(x,z))*2*Q > (abs(t0-t1)*Q+2*n)*x*z:
            return 9, ["chain",t0,t1]
    # Use equally distributed consecutive windows at three offsets, plus full span.
    # A degree-d surrogate must approximate the ranks to 1/2 + 2 |t|/Q.
    # One strict (d+2)-point cut for d also vetoes all smaller degrees.
    for d in range(min(8,len(t)-2),0,-1):
        for lo_,hi_ in ((0,len(t)-1),(0,len(t)//2),(len(t)//2,len(t)-1),
                        (len(t)//4,len(t)-1-len(t)//4)):
            if hi_-lo_ < d+1:
                continue
            ids = [lo_+i*(hi_-lo_)//(d+1) for i in range(d+2)]
            xs = [t[i] for i in ids]
            den = [prod(v-r for r in xs if r!=v) for v in xs]
            all_ = lcm(*den)
            ws = [all_//z for z in den]
            delta = abs(sum(a*y[i] for a,i in zip(ws,ids)))
            if 2*Q*delta > sum((Q+4*abs(x))*abs(a) for a,x in zip(ws,xs)):
                return d, ["poly",*xs]
    return 0,[]


def node(data,start,n,cuts):
    xs = positions(start,n)
    center = start+n//2
    d,proof = evidence([x-center for x in xs],[data[x] for x in xs],n)
    if d:
        cuts.append([start,n,d,*proof])
    leaf = 8+4*(d+1) if d<8 else 10**9
    if n <= STRIDE or leaf<=24:
        assert leaf < 10**9
        return leaf,1
    left = node(data,start,n//2,cuts)
    right = node(data,center,n//2,cuts)
    return min((leaf,1),(left[0]+right[0],left[1]+right[1]))


def main():
    tic = time.monotonic()
    raw,refs = ranks()
    g = gzip.compress(raw,mtime=0)
    (HERE/"ranks.u32le.gz").write_bytes(g)
    results = {}
    cuts = []
    for (fn,e),rows in parse(raw,True).items():
        key = LANES[fn]+":"+str(e)
        ws = []
        size, leaves = node(rows,0,ROOT,ws)
        results[key] = {"byte_lb":size,"optimistic_leaves_at_min":leaves,
                        "proofs":dict(Counter(x[3] for x in ws))}
        cuts += [[fn,e,*r] for r in ws]
    certs = "".join(json.dumps(r,separators=(",",":"))+"\n" for r in cuts).encode()
    compressed = gzip.compress(certs,mtime=0)
    (HERE/"cuts.jsonl.gz").write_bytes(compressed)
    out = {"freeze_sha256":digest((HERE/"FREEZE.md").read_bytes()),
           "driver_sha256":digest(Path(__file__).read_bytes()),"helpers":PINS,"exact_c":refs,
           "grid":"5 lanes x 9 binades x (2048 stride 4096 + right endpoint)",
           "natural_rne_count":len(raw)//4,"ranks_sha256":digest(raw),"gzip_sha256":digest(g),
           "cuts_raw_sha256":digest(certs),"cuts_gzip_sha256":digest(compressed),
           "certificates":len(cuts),"counts":dict(Counter(w[5] for w in cuts)),
           "byte_lb":sum(r["byte_lb"] for r in results.values()),
           "by_lane":{f:sum(v["byte_lb"] for k,v in results.items() if k.startswith(f+":")) for f in LANES},
           "seconds":round(time.monotonic()-tic,3),"bins":results}
    (HERE/"screen.json").write_bytes((json.dumps(out,indent=2)+"\n").encode())
    print(out["seconds"],out["certificates"],out["counts"],out["byte_lb"],out["by_lane"])


if __name__ == "__main__":
    main()
