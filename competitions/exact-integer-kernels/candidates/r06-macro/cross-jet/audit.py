"""Rational rectangle replay and extremal bounds via balanced integer degrees."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
import json
from math import lcm,prod
from time import monotonic

from screen import HERE, N, U, DX, DY, rows, sha, save


@lru_cache(None)
def cap(x,y):
    def cost(edge,m):
        q,r = divmod(edge,m)
        return m*q*(q-1)//2+q*r
    a,b = 0,x*y+1
    while b>a+1:
        e = (a+b)//2
        if 2*cost(e,x) <= y*(y-1) and 2*cost(e,y)<=x*(x-1):
            a = e
        else:
            b = e
    return a


def check(s,n,k,K,h,u,v,sparse):
    L,W = 2**s,2**(32-s)
    # A short pair exists by a pigeonhole bound on consecutive gaps.
    D = min(d for d in range(1,128) if (d+1)*(h-1)>127)
    assert D*(2+127*(2+127*K)) < W
    modulus = F(W,lcm(*range(1,D+1))**2)
    err = F(2,h-1)+127*K
    iy = min(1+64*err,1+127**2*K/8) if h>=65 else 1+64*err
    # Upper bound on the magnitude at largest spacings; lower separation
    # divided by x*y is hardest when both spacings are smallest.
    x,y = u*DX,v*DY
    assert k > 4*iy/(x*y)+L*(K+2*err/x)*(K+2*err/y)
    x,y = (n-1)*DX,255*DY
    assert K*x*y+4*iy+L*(K*x+2*err)*(K*y+2*err) < modulus
    ix = Counter(len(range(i,n,u)) for i in range(u))
    jy = Counter(len(range(j,256,v)) for j in range(v))
    dense = sum(a*b*cap(i,j) for i,a in ix.items() for j,b in jy.items())
    assert n*256-dense == sparse
    return dense*128+sparse*(h-1)


def run():
    tic = monotonic()
    d = json.loads((HERE/"screen.json").read_bytes())
    b = json.loads((HERE/"budget.json").read_bytes())
    assert sha("screen.py")==d["driver"] and sha("PLAN.md")==d["plan"]
    assert sha("budget.py")==b["driver"] and sha("screen.json")==b["geometry"]
    hist = Counter()
    total = 0
    for src,r in zip(rows(),d["rows"],strict=True):
        assert src["f"]==r["function"] and src["base"]==r["base"]
        e = ((int(src["base"],16)>>23)&255)-127
        # f'' has magnitude <= y (exp, sigma), <=2*y (tanh).
        K = F(2)**(2*e-22)*(2 if src["f"]=="tanh" else 1)
        parts = src["parts"]
        rates = [F(p["rate_floor_q128"],U) for p in parts]
        scores=[]
        for s,(n,segments) in enumerate(r["prices"]):
            span = 1<<(32-s)
            t = 0
            for p,(m,first,count,w),v in zip(parts,segments,rates,strict=True):
                lo,hi = (int(p[i],16)%N for i in ("first","last"))
                assert hi-lo+1==p["n"]
                k = F(p["k_floor_q128"],U)
                assert 0<k<=K
                q = hi-lo+1
                if w:
                    assert lo<=first*DX and (first+count)*DX<=hi+1
                    q -= count*DX-check(s,count,k,K,*w)
                    hist[w[0]] += 1
                assert m==min(q,1+span//v)
                t += m
            assert n==min(t,len(parts)+span//min(rates))
            scores.append(n)
        assert len(scores)==32 and r["cap"]==max(scores)
        total += N-max(scores)
    assert total==d["misses"]
    for result in b["proxy"].values():
        factor = prod((y/x)**w for l in result["lanes"].values() for (x,y,_),w in
                      zip(l,(.55,.30,.05)))**(1/6)
        for name,y in result["ratios"].items():
            size = prod((f+4096+65536+(t if name=="plus_old" else 0))/(t+65536)
                        for f,t in zip(b["front_sizes"],b["old_sizes"]))**.25
            assert abs(size*factor-y)<1e-12
    return {"driver":sha("audit.py"),"budget":sha("budget.json"),"geometric_cuts":sum(hist.values()),
            "by_min_hits":dict(hist),"signed_rows":len(d["rows"]),"required_declines":total,
            "group_combinations":len(b["proxy"])*2,"seconds":round(monotonic()-tic,3)}


if __name__=="__main__":
    result=run()
    save("audit.json",result)
    print(result)
