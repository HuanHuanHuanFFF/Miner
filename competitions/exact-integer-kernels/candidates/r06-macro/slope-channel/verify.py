"""Rational replay of the label and common-column counts; historical costing."""
from fractions import Fraction as F
from math import lcm,prod
from hashlib import sha256
from pathlib import Path
import gzip
import json
import sys
from time import monotonic
from screen import HERE,N,U,Q,DX,DY,PARENT,save,sha,source


def density(h,n,k,K,s):
    D = max(d for d in range(1,128) if d*(h-1)<=127)
    W,L = Q>>s,1<<s
    assert W > D*(2+127*(2+127*K))
    shifts = {F(j,d) for d in range(1,D+1) for j in range(d)}
    nlabels = min(256,len(shifts)*(1+int(L*((DX-1)*K+F(4,h-1)))))
    period = F(W,lcm(*(x.denominator for x in shifts)))
    margin = 4*(1+F(127**2,8)*K+max(0,65-h)*(F(2,h-1)+127*K))
    # Test with the exact fractional margin; the stored caps round it up.
    pairs = 0
    for d in range(1,n):
        step = DX*DY*d
        near = 1+margin//(step*k)
        nperiods = (K*step*255+margin)//period
        farther = nperiods*(1+2*margin//(step*k))
        pairs += (n-d)*min(256,nlabels*(near+farther))
    return nlabels,pairs


def verify():
    d = json.loads((HERE/"screen.json").read_bytes())
    assert d["driver"]==sha("screen.py") and d["plan"]==sha("PLAN.md")
    raw = gzip.decompress((HERE/"proofs.jsonl.gz").read_bytes())
    assert d["proofs"]==sha("proofs.jsonl.gz") and d["unpacked"]==sha256(raw).hexdigest()
    records = {tuple(r[:3]):r[3:] for r in map(json.loads,raw.splitlines())}
    assert len(records)==d["used"]
    claims=0
    for i,(r,p) in enumerate(zip(d["rows"],source(),strict=True)):
        assert r["f"]==p["f"] and r["base"]==p["base"]
        e = ((int(r["base"],16)>>23)&255)-127
        fac = 2 if r["f"]=="tanh" else 1
        for s,limit in enumerate(r["caps"]):
            W = Q>>s
            total=0
            vmin = min(x["rate_floor_q128"] for x in p["parts"])
            for j,x in enumerate(p["parts"]):
                m = min(x["n"],1+W*U//x["rate_floor_q128"])
                if (i,s,j) in records:
                    allowed,tests = records.pop((i,s,j))
                    lo,hi = (int(x[a],16)%N for a in ("first","last"))
                    n = sum(lo<=k*DX and k*DX+DX-1<=hi for k in range(256))
                    v = F(x["spread_upper_q128"]+1+x["rate_floor_q128"],U)
                    K = min(F(2)**(2*e-22),F(2)**(e-23)*v)*fac
                    k = F(x["k_floor_q128"],U)
                    assert 0<k<=K and n>1
                    levels = {}
                    for h,holes,labels,edges in tests:
                        distinct,charge = density(h,n,k,K,s)
                        assert distinct<=labels and charge<=edges
                        # With one more dense cell, even the most balanced
                        # placement would demand too many shared columns.
                        a,b = divmod(n*256-holes+1,256)
                        assert a*b+128*a*(a-1)>edges
                        assert h in d["levels"] and 1<=holes<=256*n
                        levels[h] = holes
                        claims+=1
                    lost = sum(max((w for h,w in levels.items() if h<=i0),default=0)
                               for i0 in range(1,129))
                    assert allowed == x["n"]-lost < m
                    m=allowed
                total+=m
            assert min(total,len(p["parts"])+W*U//vmin)==limit
        assert len(r["caps"])==32 and r["hit"]==max(r["caps"])
    assert not records and claims==d["thresholds"] and sum(N-x["hit"] for x in d["rows"])==d["misses"]
    return d


def run():
    tic=monotonic()
    d=verify()
    local=sys.modules.pop("screen")
    sys.path.insert(0,str(PARENT))
    try:
        import price
        assert Path(price.__file__).resolve()==PARENT/"price.py"
        lanes,pins=price.history()
    finally:
        sys.modules["screen"]=local
        sys.path.pop(0)
    charges={}
    for cost,miss in ((0,"tag"),(8,"free"),(8,"tag"),(8,"post"),(14,"post")):
        sub={}
        for (a,f),xs in lanes.items():
            caps={int(v["base"],16):v["hit"] for v in d["rows"] if v["f"]==f}
            sub[a+"/"+f]=[price.tally(xs,f,g,caps,cost,miss) for g in range(3)]
        instr=prod((b/a)**w for v in sub.values() for w,(a,b,_) in zip(price.POWERS,v))**(1/6)
        size=lambda B,c:prod((65536+fr+B+c*old)/(65536+old)
                             for fr,old in zip(price.FRONT,price.OLD))**.25
        ratios=[instr*size(b,c) for b,c in ((5120,0),(4096,0),(5120,1))]
        charges[f"{cost}/{miss}"]={"groups":sub,"ratios":ratios}
    return {"driver":sha("verify.py"),"parent":sha("screen.json"),"geometry_checks":d["thresholds"],
            "pins":pins,"grid_pairs":sum(map(len,lanes.values())),"mandatory_misses":d["misses"],
            "size_order":"bank 5120 / bank 4096 / bank 5120 plus old","price":charges,
            "seconds":round(monotonic()-tic,3)}


if __name__=="__main__":
    r=run()
    save("verified.json",r)
    print(r["mandatory_misses"],r["geometry_checks"],r["seconds"])
    print({k:v["ratios"] for k,v in r["price"].items()})
