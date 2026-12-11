"""Check Q128 envelopes independently, then use the common extraction width and guard."""
from fractions import Fraction as F
from itertools import combinations
import json
from math import isqrt
from pathlib import Path
import struct
import sys

import check as c

N, n, Q = c.N,c.n,c.Q
R = c.verify
comb = list(combinations(range(32),2))


def state(f,w):
    lo,hi = R.bounds(w%(1<<31))
    def y(v):
        if f=="exp":
            return F(R.ONE,v) if w>>31 else F(v,R.ONE)
        if f=="sigmoid":
            return F(R.ONE if w>>31 else v,R.ONE+v)
        return F(v*v-R.ONE**2,v*v+R.ONE**2)
    a,b = sorted((y(lo),y(hi)))
    k = 0
    while a < F(2)**k:
        k -= 1
    while a >= F(2)**(k+1):
        k += 1
    assert F(2)**k <= a <= b < F(2)**(k+1)
    return a,b,k


def geometry(f,w,ab):
    a,b,j = state(f,w)
    x,y,h = state(f,w+n-1)
    if j!=h:
        return (*ab,None,None)
    lo,hi = min(a,x),max(b,y)
    # Signed second derivative, including the possible local extreme.
    if f=="exp":
        vals = [lo,hi]
    elif f=="sigmoid":
        vals = [t-3*t**2+2*t**3 for t in (lo,hi)]
        if (6*lo*(1-lo)-1)*(6*hi*(1-hi)-1)<=0:
            vals.append(F(1 if hi<F(1,2) else -1,10))
    else:
        vals = [2*t**3-2*t for t in (lo,hi)]
        if 3*lo**2<=1<=3*hi**2:
            vals.append(F(-4,5))
    scale = Q*F(2)**(23-j)*F(2)**(2*((w>>23&255)-150))
    return (*ab,min(vals)*scale//1,-((-max(vals)*scale)//1))


def cap(a,b,W):
    if a[0] > b[1]+W or b[0] > a[1]+W:
        return 0
    if a[2] is None or b[2] is None:
        return n
    x,y = a[2]-b[3],a[3]-b[2]
    if x<=0<=y:
        return n
    lo,hi = sorted((abs(x),abs(y)))
    B = isqrt(48*Q//lo)+2
    best = n
    for b in range(9):
        h = n >> b
        pieces = (1<<b)+1
        if B*pieces>=best:
            break
        D = ((W-6*h)*Q-1)//(6*Q+hi*h*h)
        if D>0:
            assert D*(6*Q+hi*h*h)+6*h*Q < W*Q
            sparse = (h+D)//(D+1)
            best = min(best,pieces*B+n//(D+1),pieces*max(sparse,B))
    return best


def fill(p,k):
    # Binary search the maximum balanced number of occupied cells.
    lo,hi = 0,n*k+1
    while hi-lo>1:
        h = (lo+hi)//2
        z,r = divmod(h,n)
        if n*z*(z-1)//2+r*z<=p:
            lo = h
        else:
            hi = h
    return lo


def examine(r):
    f,w = r["f"],int(r["base"],16)
    gs = [geometry(f,w+i*n,ab) for i,ab in enumerate(r["endpoints"])]
    assert c.sha(str([a[2:] for a in gs]).encode())==r["q128_curvature_hash"]
    old = {(i,j):c.pair(gs[i],gs[j]) for i,j in comb}
    assert c.sha(struct.pack("<496I",*old.values()))==r["pairs_le32_hash"]
    budget = 0
    guard = 0
    min_pair = None
    for s in range(32):
        W = 1<<(32-s)
        if max(sum(v[0]<=g[1]+W and v[1]>=g[1] for v in gs)
               for g in gs)*n <= budget:
            # Use this early exit only if no fully shared phase is possible.
            if max(g[0] for g in gs) > min(g[1] for g in gs)+W:
                break
        bounds = {(i,j):cap(gs[i],gs[j],W) for i,j in comb}
        assert all(v<=old[k] for k,v in bounds.items())
        h = min(sum(fill(sum(bounds[p] for p in combinations(range(t,32,stride),2)),
                         32//stride) for t in range(stride))
                for stride in (1,2,4,8,16))
        # Any phase hits a subset in one interval of width W.
        maxwindows = max(sum(v[0]<=g[1]+W and v[1]>=g[1] for v in gs) for g in gs)
        budget = max(budget,min(h,maxwindows*n))
        win = min(bounds,key=bounds.get)
        p = bounds[win]
        if p>guard or min_pair is None:
            guard = p
            min_pair = [s,*win,p]
    assert budget<=r["cap"] and guard*32<=budget
    return {"base":r["base"],"f":f,"cap":budget,
            "guard":32*(guard//256*256),"pair":min_pair}


def main():
    original = (c.HERE/"proof.json").read_bytes()
    doc = json.loads(original)
    assert doc["script"]==c.sha((c.HERE/"check.py").read_bytes())
    rs = [examine(r) for r in doc["rows"]]
    out = {"proof":c.sha(original),"script":c.sha(Path(__file__).read_bytes())}
    for key in ["cap","guard","one_table"]:
        cs = [dict(r,cap=(r[key] if key!="one_table" else min(a["guard"] for a in rs)))
              for r in rs]
        by = {f:sum(N-r["cap"] for r in cs if r["f"]==f) for f in c.geo.FN}
        data = {"by_function":by,"miss":sum(by.values()),"costs":c.costs(cs)["cases"]}
        out[key] = data
        print(key, by, data["miss"], {k:round(v["probe_only"],7)
             for k,v in data["costs"].items()}, data["costs"]["tag"]["defer"])
    raw = (json.dumps(dict(out,rows=rs),separators=(",",":"))+"\n").encode()
    p = c.HERE/"audit.json"
    if "--emit" in sys.argv:
        p.write_bytes(raw)
    else:
        assert p.read_bytes()==raw


if __name__=="__main__":
    main()
