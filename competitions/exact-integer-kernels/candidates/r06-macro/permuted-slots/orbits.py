"""Certified pair limits over all odd permutations. No scores or fitted coefficients."""
from fractions import Fraction as F
from hashlib import sha256
import gzip
import json
from math import factorial
from pathlib import Path
from time import monotonic

import numpy as np

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent/"dispatch-residual"
N,M,U = 1<<23,256,1<<128
W = N//M
PINS = {"caps.json":"dc95fc43e366ab00bcaa00b4f19bd06d4657ece24f4adf7647b907489919bcb1",
        "price.py":"644e9a14d04ca06b351cd45a82e5144967685cc92394005220924cb95e68e972",
        "screen.py":"e1ee6b330e22769475d979b99e6956199c9f2b1a2a737d4618e4b0701c88418a",
        "audit.json":"603750352f5218cf955b973f6820753b85aaff37fb0a50d06c6bc8531c4a1f09"}


def sha(p):
    return sha256((HERE/p).read_bytes()).hexdigest()


def save(n,obj):
    (HERE/n).write_bytes((json.dumps(obj,indent=2)+"\n").encode())


def source():
    assert all(sha(PARENT/n) == h for n,h in PINS.items())
    rows = json.loads((PARENT/"caps.json").read_bytes())["rows"]
    assert len(rows) == 54
    return rows


def data(row):
    w = int(row["base"],16)
    f = row["f"]
    inc = F(2)**(((w>>23)&255)-150)*(1+(f=="tanh"))
    # log absolute derivative ratio = (b1-b2) ln2 + signed integral
    # of a constant +/-1 or -tanh(z/2). Scale all lower bounds down.
    dz = int(inc*U)
    assert dz == inc*U
    ln = sum(F(2,(2*k+1)*3**(2*k+1)) for k in range(50))
    assert int(ln*U) == int((ln+F(3,101*3**101))*U)
    parts = []
    for p in row["parts"]:
        a,b = int(p["first"],16)-w,int(p["last"],16)-w
        assert b-a+1==p["n"] and a==(parts[-1][1]+1 if parts else 0)
        z = inc*(N+a)
        u = sum(z**k/factorial(k) for k in range(13))
        lo = int((u-1)*dz/(u+1))
        r,s = ((dz,dz) if w<1<<31 else (-dz,-dz)) if f=="exp" else (-dz,-lo)
        parts.append((a,b,p["out_exp"],p["k_floor_q128"],p["rate_floor_q128"],r,s))
    assert parts[-1][1]==N-1
    return parts,int(ln*U)


def possible(gap):
    # Rank changes lie in at most two intervals of total length <=3.
    return N if not gap else M*(2+3*U//gap)


def ordered(parts,ln,l,h):
    # Starts t of non-wrapping pairs t,t+d for d in [l,h].
    n = 0
    for i,(a,b,k,curve,rate,r,s) in enumerate(parts):
        for j in range(i,len(parts)):
            c,e,q,*_ = parts[j]
            if c>b+h:
                break
            if e<a+l:
                continue
            overlap = min(b,e-l)-max(a,c-h)+1
            if i==j:
                gap = curve*l
            else:
                # Lower-bound |log(|F'(t+d)|/|F'(t)|)|, both signs.
                ranks = (k-q)*ln
                low = ranks + min(0,k-q) + min(l*r,h*r)
                high = ranks + max(0,k-q) + max(l*s,h*s)
                rho = max(0,low,-high)
                gap = (rate*rho)//(U+rho)
            n += min(overlap,possible(gap))
    return min(N-l,n)


def intervals():
    x = 1
    while x<=N//2:
        h = min(N//2,x+min(x//32,32767))
        yield x,h
        x = h+1


def limits(row):
    parts,ln = data(row)
    lut = np.zeros(N//2+1,dtype=np.int32)
    caps = []
    for l,h in intervals():
        # Simultaneously cover non-wrapping and wrapping pairs.
        simple = sum(min(b-a+1,h+possible(curve*l)) for a,b,k,curve,*_ in parts)
        both = ordered(parts,ln,l,h)+ordered(parts,ln,N-h,N-l)
        n = min(both,simple)
        assert 0<=n<=N
        lut[l:h+1] = n
        caps.append(n)
    return lut,caps


def radius(x,k):
    v = (x*k)&(N-1)
    return np.minimum(v,N-v)


def certificate(lut):
    # d1 = 1 is itself a legal inverse: its most informative single k
    # limits how much a one-lag certificate can ever prove using this LUT.
    tags = np.arange(1,W,dtype=np.int32)
    costs = lut[1:W]+M*tags
    pos = int(costs.argmin())
    ceiling = min(N,int(costs[pos]))
    if ceiling == N:
        return N,N,[]
    best = lut[1::2]+M
    choice = np.ones(len(best),dtype=np.uint16)
    # Concentrate work only on inverses that have not attained the identity bound.
    active = np.flatnonzero(best>ceiling)
    priority = list(range(2,49))+[pos+1]
    priority += [max(1,(pos+1)//d) for d in range(2,25)]
    priority += [k<<s for s in range(2,12) for k in range(8,16) if k<<s<W]
    for k in dict.fromkeys(priority):
        if not len(active):
            break
        x = 2*active+1
        v = lut[radius(x,k)]+M*k
        hit = v<best[active]
        choice[active[hit]]=k
        best[active[hit]]=v[hit]
        active = active[best[active]>ceiling]
    cost = min(N,int(best.max()))
    if cost == N:
        return cost,ceiling,[]
    # Compress the selected k as runs over positive odd representatives.
    ii = [0,*map(int,np.flatnonzero(choice[1:]!=choice[:-1])+1),len(choice)]
    runs = [[int(2*j-1),int(choice[i])] for i,j in zip(ii,ii[1:])]
    return cost,ceiling,runs


def main():
    tic = monotonic()
    records = []
    for row in source():
        lut,caps = limits(row)
        cost,identity,runs = certificate(lut)
        misses = (N-cost+1)//2
        records.append({"f":row["f"],"base":row["base"],"band_caps":caps,
                        "identity_one_lag_cap":identity,"worst_cost":cost,
                        "misses":misses,"max_inverse_then_k":runs})
    raw = "".join(json.dumps(r,separators=(",",":"))+"\n" for r in records).encode()
    (HERE/"covers.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    out = {"script":sha("orbits.py"),"freeze":sha("PLAN.md"),"sources":PINS,
           "compressed":sha("covers.jsonl.gz"),"plain":sha256(raw).hexdigest(),
           "numpy":np.__version__,"slots":M,"lag_bands":len(list(intervals())),
           "runs":sum(len(r["max_inverse_then_k"]) for r in records),
           "misses":sum(r["misses"] for r in records),"by_function":{},
           "signed_bins":{f+":"+r["base"]:r["misses"] for r in records for f in (r["f"],)},
           "seconds":round(monotonic()-tic,3)}
    for f in ("exp","sigmoid","tanh"):
        vs = [r["misses"] for r in records if r["f"]==f]
        out["by_function"][f] = [sum(v>0 for v in vs),sum(vs)]
    save("orbits.json",out)
    print(out["by_function"],out["misses"],out["runs"],out["seconds"])


if __name__=="__main__":
    main()
