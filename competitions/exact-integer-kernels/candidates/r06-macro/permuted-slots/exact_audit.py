"""Verify refined charges by separate part-pair intersection and a one-more-hit test."""
import gzip
import json
from math import prod
from time import monotonic
import numpy as np

from orbits import HERE,N,M,W,U,source,data,sha,save


def check_lags(src,stored):
    # Reuse the pinned log enclosures. Recompute pair caps by direct
    # intersections for each lag, not a merge of the ordered partitions.
    parts,ln = data(src)
    gaps = []
    for i,(a,b,k,c,v,r,s) in enumerate(parts):
        for j in range(i,len(parts)):
            x,y,q,_,v2,*_ = parts[j]
            u,t = sorted([(k-q)*ln,(k-q)*(ln+1)])
            gaps.append((a,b,x,y,x-b,y-a,c if i==j else None,v,v2,u,t,r,s))
    def linear(d):
        n = 0
        for a,b,x,y,first,last,K,v,v2,u,t,r,s in gaps:
            if not first<=d<=last:
                continue
            width = min(y,b+d)-max(x,a+d)+1
            if K:
                g = d*K
            else:
                l,h = u+d*r,t+d*s
                if l>0:
                    g = v*l//U
                elif h<0:
                    g = max((-h*v2)//U,(-h*v)//(U-h))
                else:
                    g = 0
            n += min(width,M*(2+3*U//g)) if g else width
        return n
    assert stored[0]==N
    for k in range(1,len(stored)):
        d = 256*k
        cap = sum(min(b-a+1,d+M*(2+3*U//(c*d))) for a,b,_,c,*_ in parts)
        assert stored[k] == min(cap,linear(d)+linear(N-d))


def reject_one_more(upper,d,b):
    if d["miss"]==0:
        return 0
    u = N+1-d["miss"]
    x = np.arange(1,N//256//(2*b),2,dtype=np.int64)
    span = W//(256*b)
    for q in range(1,span):
        if not len(x):
            break
        groups = M*q*256
        a,c = divmod(u,groups)
        necessary = (groups-c)*(a*(a-1)//2)+c*(a*(a+1)//2)
        if not necessary:
            break
        edges = np.zeros(len(x),dtype=np.int64)
        if b==2:
            edges += int(upper[-1])//2
        for i in range(q,span,q):
            r = (i*x)%(N//256//b)
            left = N-b*M*256*i
            if b==1:
                gap = abs((r+N//512)%(N//256)-N//512)
                edges += np.minimum(upper[gap],left)
            else:
                edges += np.minimum(upper[r],left)+np.minimum(upper[N//512-r],left)
        x = x[edges>=necessary]
    assert len(x)==0
    return N//(256*4*b)


def run():
    tic = monotonic()
    doc = json.loads((HERE/"refine.json").read_bytes())
    prev = json.loads((HERE/"even.json").read_bytes())
    for p,k in (("refine.py","driver"),("even.json","prior"),("precise.u32le.gz","limits")):
        assert sha(p)==doc[k]
    caps = np.frombuffer(gzip.decompress((HERE/"precise.u32le.gz").read_bytes()),dtype="<u4").reshape(54,-1).astype(np.int64)
    assert caps.shape==(54,16385)
    count = 0
    for src,r,old,table in zip(source(),doc["rows"],prev["rows"],caps,strict=True):
        assert src["f"]==r["f"]==old["f"] and src["base"]==r["base"]==old["base"]
        check_lags(src,table)
        count += reject_one_more(table,r["odd_certificate"],1)
        count += reject_one_more(table,r["twice_odd_certificate"],2)
        groups = N//4
        if r["mult_four_certificate"]:
            a,c = divmod(N-r["mult_four_certificate"]+1,groups)
            assert groups*a*(a-1)//2+c*a>table[8192]+table[-1]//2
        assert r["odd"]==max(old["odd"],r["odd_certificate"]["miss"])
        assert r["even"]==min(max(old["twice_odd"],r["twice_odd_certificate"]["miss"]),
                              max(old["divisible_by_four"],r["mult_four_certificate"]))
        assert r["any"]==min(r["odd"],r["even"])
    for key,v in doc["summary"].items():
        assert v["total"]==sum(r[key] for r in doc["rows"])
        for s in v["price"].values():
            inst = prod((b/a)**w for lane in s["groups"].values()
                        for (a,b,_),w in zip(lane,(.55,.30,.05)))**(1/6)
            for b,result in zip((4096,2048),s["private_shared"],strict=True):
                assert abs(result-inst*(((65536+12688+b)*(65536+12568+b))/
                           ((65536+18960)*(65536+20500)))**.25)<1e-12
    return {"driver":sha("exact_audit.py"),"refinement":sha("refine.json"),
            "checked_nonzero_circular_lags":54*16384,"one_more_hit_refutations":count,
            "any_multiplier_deferrals":doc["summary"]["any"]["total"],
            "seconds":round(monotonic()-tic,3)}


if __name__=="__main__":
    d=run()
    save("exact_audit.json",d)
    print(d)
