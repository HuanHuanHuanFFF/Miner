"""Check each lag certificate and each partition of the address permutation."""
from fractions import Fraction as F
from hashlib import sha256
import gzip
import json
from math import factorial,prod
from time import monotonic

import numpy as np

from orbits import HERE,N,M,W,U,intervals,source,sha,save


def certifier(row):
    # Rebuild derivative factors as rationals.  Use an extra positive Taylor
    # term in tanh(z/2), and enclose log 2 with the integral geometric remainder.
    start = int(row["base"],16)
    step = F(2)**(((start>>23)&255)-150)*(1+(row["f"]=="tanh"))
    loglo = sum(F(2,(2*i+1)*3**(2*i+1)) for i in range(60))
    loghi = loglo+F(3,121*3**121)
    segments = []
    for p in row["parts"]:
        l,h = int(p["first"],16)-start,int(p["last"],16)-start
        k,v = F(p["k_floor_q128"],U),F(p["rate_floor_q128"],U)
        z = step*(N+l)
        small = sum(z**i/factorial(i) for i in range(14))
        m = (small-1)/(small+1)
        if row["f"] == "exp":
            slopes = (-step,-step) if start>>31 else (step,step)
        else:
            slopes = (-step,-step*m)
        segments.append((l,h,p["out_exp"],k,v,slopes))
    def band(lag_lo,lag_hi):
        count = 0
        for lo,hi,b,k,v,slopes in segments:
            for x,y,c,*_ in segments:
                left,right = max(lo,x-lag_hi),min(hi,y-lag_lo)
                if left>right:
                    continue
                if b==c:
                    assert lo==x
                    gap = k*lag_lo
                else:
                    delta = [(b-c)*u for u in (loglo,loghi)]
                    delta2 = [j*t for j in (lag_lo,lag_hi) for t in slopes]
                    rho = max(0,min(delta)+min(delta2),-max(delta)-max(delta2))
                    gap = v*rho/(1+rho)
                limit = M*(2+3//gap) if gap else N
                count += min(limit,right-left+1)
        return min(count,N-lag_lo)
    def check(l,h):
        easy = sum(min(y-x+1,h+M*(2+3//(k*l))) for x,y,b,k,v,s in segments)
        return min(easy,band(l,h)+band(N-h,N-l))
    return check


def check_orbit(rec,lut):
    n = rec["worst_cost"]
    if not rec["max_inverse_then_k"]:
        assert n==N and rec["misses"]==0
        return 0
    lo = 1
    for hi,k in rec["max_inverse_then_k"]:
        assert hi%2 == 1 and lo <= hi < N//2 and 0<k<W
        x = np.arange(lo,hi+1,2,dtype=np.int64)
        # Independent absolute distance to the closest multiple of N.
        gap = abs(x*k-((x*k+N//2)//N)*N)
        assert gap.min() > 0 and (lut[gap]+M*k).max() <= n
        lo = hi+2
    assert lo==N//2+1 and (N-n+1)//2==rec["misses"]
    return N//4


def check_chains(row,lut):
    # Use a fixed modulus 16384 for all lengths. Invert the convex integer
    # pair bound by binary search instead of taking support lines.
    x = np.arange(1,8192,2,dtype=np.int64)
    result = np.zeros(len(x),dtype=np.int64)
    for q in (2,4,8,16,32,64):
        groups = N//q
        pairs = np.zeros(len(x),dtype=np.int64)
        for i in range(1,q):
            d = (i*x% (M*q))*(W//q)
            pairs += np.minimum((q-i)*groups,lut[np.minimum(d,N-d)])
        lo,hi = np.zeros_like(pairs),np.full(len(x),N+1,dtype=np.int64)
        for _ in range(24):
            mid = (lo+hi)//2
            a,b = np.divmod(mid,groups)
            ok = a*(a-1)//2*groups+a*b <= pairs
            lo = np.where(ok,mid,lo)
            hi = np.where(ok,hi,mid)
        assert np.all(hi==lo+1)
        actual = [N-int(lo.max()),N-int(lo[0]),int(pairs.max())]
        assert actual==row["by_length_miss_bound_identity_miss_max_pairs"][str(q)]
        result = np.maximum(result,N-lo)
    assert result.min()==row["all_lengths_misses"]
    assert row["combined"]==max(int(result.min()),row["single"])


def run():
    tic = monotonic()
    orig = json.loads((HERE/"orbits.json").read_bytes())
    extra = json.loads((HERE/"chains.json").read_bytes())
    prices = json.loads((HERE/"prices.json").read_bytes())
    assert orig["script"]==sha("orbits.py") and orig["freeze"]==sha("PLAN.md")
    assert extra["driver"]==sha("chains.py") and extra["limits"]==sha("orbits.json")
    assert prices["driver"]==sha("prices.py") and prices["parent"]==sha("chains.json")
    assert orig["compressed"] == sha("covers.jsonl.gz")
    raw = gzip.decompress((HERE/"covers.jsonl.gz").read_bytes())
    assert sha256(raw).hexdigest()==orig["plain"]
    tested = bands = 0
    for row,r,cert in zip(source(),map(json.loads,raw.splitlines()),extra["rows"],strict=True):
        assert row["base"]==r["base"]==cert["base"] and row["f"]==r["f"]==cert["f"]
        assert r["misses"]==cert["single"]
        test = certifier(row)
        lut = np.zeros(N//2+1,dtype=np.int32)
        first = 1
        for (l,h),n in zip(intervals(),r["band_caps"],strict=True):
            assert first==l and 1<=l<=h<=N//2
            assert test(l,h)<=n<=N
            lut[l:h+1] = n
            bands += 1
            first=h+1
        assert first==N//2+1
        tested += check_orbit(r,lut)
        check_chains(cert,lut)
    count = 0
    for case in prices["cases"].values():
        instr = prod((y/x)**w for groups in case["groups"].values()
                     for (x,y,z),w in zip(groups,(.55,.30,.05)))**(1/6)
        for key,v in case["ratio"].items():
            add = key.endswith("_plus_old")
            size = prices["appended_bytes"][key.removesuffix("_plus_old")]
            factor = prod((65536+f+size+old*add)/(65536+old) for old,f in
                          zip(prices["old_sizes"],prices["front_sizes"]))**.25
            assert abs(factor*instr-v) < 1e-12
            count+=1
    return {"driver":sha("audit.py"),"parents":{n:sha(n+".json") for n in ("orbits","chains","prices")},
            "band_caps":bands,"single_inverse_checks":tested,"joint_representatives_per_row":4096,
            "chained_bounds_verified":54*4096*6,"price_recombinations":count,
            "total":sum(r["combined"] for r in extra["rows"]),"seconds":round(monotonic()-tic,3)}


if __name__=="__main__":
    output = run()
    save("audit.json",output)
    print(output)
