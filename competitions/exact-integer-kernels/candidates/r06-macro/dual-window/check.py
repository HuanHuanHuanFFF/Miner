"""Dual-window co-hit certificate. Integer arithmetic after endpoint enclosure."""
from hashlib import sha256
from importlib import util
from itertools import combinations
import json
from math import exp, fsum, isqrt, log, prod
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
PINS = {
    "dispatch-residual/screen.py":"e1ee6b330e22769475d979b99e6956199c9f2b1a2a737d4618e4b0701c88418a",
    "dispatch-residual/price.py":"644e9a14d04ca06b351cd45a82e5144967685cc92394005220924cb95e68e972",
    "cold-engine/model.py":"15ee6ab70406d9e7b57ea46f52aa3c7a019c4d5251fc85e6d9473343cdf22645",
    "astra-front/audit.py":"15d1f3f9ae1c987d602d2b617cc7e02619e81d78474d385220228fa9cd406779"
}


def sha(raw):
    return sha256(raw).hexdigest()


def mod(k):
    p = HERE.parent/k
    assert sha(p.read_bytes()) == PINS[k]
    spec = util.spec_from_file_location(p.stem,p)
    m = util.module_from_spec(spec)
    sys.modules[p.stem] = m
    spec.loader.exec_module(m)
    return m


geo = mod("dispatch-residual/screen.py")
fee = mod("dispatch-residual/price.py")
model = mod("cold-engine/model.py")
model.HERE = HERE  # GCC and oracle scratch inside this new directory.
verify = mod("astra-front/audit.py")
Q, N, n = geo.Q, geo.N, 1 << 18
R = geo.R
assert Q == 1 << 128 and N == 32*n


def endpoints(f,w,oracle):
    a,b,j,r = geo.endpoint(f,w)
    assert r == oracle(w)
    verify.verify(f,w,r)
    return a,b,j,r


def curve(f,start,oracle):
    a,b,j,l = endpoints(f,start,oracle)
    c,d,h,r = endpoints(f,start+n-1,oracle)
    ends = min(l,r),max(l,r)
    if h != j:
        return (*ends,None,None)
    x, y = min(a,c),max(b,d)
    assert x > 0 and (f!="sigmoid" or x>R(1,2) or y<R(1,2))
    # |f''| has no interior minimum on this interval. If a stationary
    # point is present, use a rational upper bound on its maximum.
    v = [geo.k2(f,z) for z in (x,y)]
    lo,hi = min(v), max(v)
    if f=="sigmoid" and (1-6*x+6*x*x)*(1-6*y+6*y*y) <= 0:
        hi = R(1,10)  # maximum sqrt(3)/18
    if f=="tanh" and (1-3*x*x)*(1-3*y*y) <= 0:
        hi = R(4,5)   # maximum 4 sqrt(3)/9
    if f=="tanh" or (f=="sigmoid" and x>R(1,2)):
        lo,hi = -hi,-lo
    e = (start>>23 & 255)-127
    mul = R(2)**(2*e-23-j)*Q
    return *ends, int(lo*mul//1), int(-((-hi*mul)//1))


def pair(a,b):
    # Co-hits force 2^(32-s) >= gap even with an arbitrary shared phase.
    gap = max(2,a[0]-b[1],b[0]-a[1])
    W = 1 << (gap-1).bit_length()
    if a[2] is None or b[2] is None:
        return n
    k = max(a[2]-b[3], b[2]-a[3])
    if k <= 0:
        return n
    K = max(a[3]-b[2], b[3]-a[2])
    assert K >= k
    # Radius 3 = RNE difference + two carrier truncations + oracle bit.
    dense = 2 + isqrt(48*Q//k)
    if dense*2 >= n:
        return n
    best = n
    for m in (1,2,4,8,16,32,64,128):
        if dense*(m+1) >= best:
            break
        h = n//m
        # D(6+K h²) + 6h < W. Q128 for K.
        D = ((W-6*h)*Q-1)//(6*Q+K*h*h)
        if D >= 1:
            best = min(best, dense*(m+1) + n//(D+1))
    return best


def upper(q,p):
    # For every phase with z hits, binom(z,2) >= j*z - j*(j+1)/2.
    ub = min((q*n, *(p//j+n*(j+1)//2 for j in range(1,q))))
    # Independent balanced degree recovery including endpoints.
    def need(t):
        a,b = divmod(t,n)
        return a*(a-1)*n//2 + a*b
    assert 0 <= ub <= q*n and need(ub) <= p
    assert ub==q*n or need(ub+1)>p
    return ub


def row(f,base,oracle):
    windows = [curve(f,base+i*n,oracle) for i in range(32)]
    ps = {(i,j):pair(windows[i],windows[j]) for i,j in combinations(range(32),2)}
    bounds = []
    for stride in (1,2,4,8,16):
        count = 0
        for r in range(stride):
            ids = range(r,32,stride)
            count += upper(len(ids),sum(ps[x] for x in combinations(ids,2)))
        bounds.append(count)
    return {"f":f,"base":f"{base:08x}","cap":min(bounds),"by_stride":bounds,
            "seams":sum(a[2] is None for a in windows),
            "endpoints":[list(a[:2]) for a in windows],
            "q128_curvature_hash":sha(str([a[2:] for a in windows]).encode()),
            "pairs_le32_hash":sha(struct.pack("<496I",*ps.values()))}


def costs(results):
    lanes,hashes = fee.history()
    sizes = [v+2304 for v in fee.FRONT]
    cases = {}
    for name,ignore,extra,miss in (("unrestricted",True,8,"tag"),("free",False,8,"free"),
            ("tag",False,8,"tag"), ("post",False,8,"post"), ("ledger",False,15,"post")):
        caps = {f:{int(r["base"],16):N if ignore else r["cap"] for r in results
                   if r["f"]==f} for f in geo.FN}
        groups = {(t,f):[fee.tally(items,f,g,caps[f],extra,miss)
                           for g in range(3)] for (t,f),items in lanes.items()}
        base = exp(fsum(w*log(m/p)/6 for grp in groups.values()
                           for w,(p,m,_) in zip(fee.POWERS,grp,strict=True)))
        def priced(old):
            return base*prod((65536+a+old*b)/(65536+b) for a,b in
                             zip(sizes,fee.OLD,strict=True))**.25
        cases[name] = {"fee":extra, "miss":miss, "probe_only":priced(0),
                       "plus_old":priced(1),
                       "defer":[groups[fee.TGT[0],f][0][2] for f in geo.FN]}
    return {"source":hashes,"sizes":sizes,"cases":cases}


def main():
    with model.oracle() as oracle:
        rs = [row(f,b+sign,call) for f,call in zip(geo.FN,oracle,strict=True)
              for sign in (0,geo.SIGN) for b in range(geo.LO,geo.HI,N)]
    assert len(rs)==54
    by = {f:sum(N-r["cap"] for r in rs if r["f"]==f) for f in geo.FN}
    data = {"script":sha(Path(__file__).read_bytes()),"plan":sha((HERE/"PLAN.md").read_bytes()),
            "pins":PINS,"kit":model.REF,"oracle_calls":len(rs)*64,
            "seams":sum(r["seams"] for r in rs),"by_function":by,
            "miss":sum(by.values()),"costs":costs(rs)}
    print(json.dumps(data,indent=2))
    raw = (json.dumps(dict(data,rows=rs),separators=(",",":"))+"\n").encode()
    out = HERE/"proof.json"
    if "--emit" in sys.argv:
        out.write_bytes(raw)
    else:
        assert out.read_bytes() == raw


if __name__=="__main__":
    main()
