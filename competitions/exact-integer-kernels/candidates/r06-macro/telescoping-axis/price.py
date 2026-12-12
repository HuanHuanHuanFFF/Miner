"""Three histories on one grid: public old, exact-high control and translated low."""
from collections import Counter
import gzip
import json
from math import fsum,prod
import struct
from synth import HERE,M,T,LO,ARCH,sha,digest,save,base
from host import CONTROL


def run():
    h,t=[json.loads((HERE/(n+".json")).read_bytes()) for n in ("host","target")]
    assert t["driver"]==sha("machine.py") and t["host"]==sha("host.json")
    assert all(sha(n)==v for ob in t["objects"].values() for n,v in ob["files"].items())
    raw=gzip.decompress((HERE/"trace.jsonl.gz").read_bytes())
    assert digest(raw)==t["plain"] and sha("trace.jsonl.gz")==t["trace"]
    assert sha(CONTROL/"SHA256SUMS")==h["prior"]
    old=CONTROL/"carry"
    comp=json.loads((old/"target.json").read_bytes())
    assert sha(old/"target.u32le.gz")==comp["trace"]
    paired={r[1]:r for r in struct.iter_unpack("<6I",gzip.decompress((old/"target.u32le.gz").read_bytes())) if r[0]==0}
    grid={r[0]:r for r in map(json.loads,raw.splitlines()) if r[1]}
    assert len(grid)==6728
    p=base().parent()
    m=p.helper("central-budget/screen.py")
    dev,meta=p.helper("fused-coordinate/test.py").dev()
    oldsize=(18960,20500)
    prices={}
    for j,a in enumerate(ARCH):
        obj=t["objects"][a]
        def fee(key):
            fees=list(map(int,obj["paths"][key]))
            assert len(fees)==1
            return fees[0]
        hit,miss=fee("hit"),fee("decline")
        high,drop=json.loads((old/"price.json").read_bytes())["detail"]["volume/"+a+"/exp"]["hit_miss"]
        rates=dev[a,0]
        strata=m.strata([(w,n) for w,(_,n) in rates.items()])
        mu=m.measure(strata,"exp",lambda f,s:None)
        band=[Counter() for _ in range(4)]
        chunks={k:[] for k in ("base","sample","lo","hi","inside","high_only","pick")}
        for i,(w,(y,n)) in enumerate(rates.items()):
            r=grid[w]
            assert r[2]==paired[w][2]==y and r[4]==paired[w][3]
            cost=r[5+j]
            yes=bool(r[3])
            prev=mu[i]*n
            paid=mu[i]*(cost+(0 if yes else n))
            chunks["base"].append(prev)
            chunks["sample"].append(paid)
            if not LO<=w<LO+4*M:
                assert not yes and cost==fee("out")
                for k in ("lo","hi"):
                    chunks[k].append(paid)
                for k in ("inside","high_only","pick"):
                    chunks[k].append(prev)
                continue
            ix=(w-LO)>>17
            start,neither,high_only,low_only,both,_=h["groups"][ix]
            assert start==w&~131071 and sum((neither,high_only,low_only,both))==2*T
            assert cost==(hit if yes else miss)
            c=paired[w][4+j]
            assert c==(high if r[4]>1 else drop)
            declined=neither+high_only
            penalty=miss+n-hit
            surcharge=drop+n-high
            assert min(penalty,surcharge)>0
            l,u=strata[i][4]
            def low_case(base,extra,count,reverse=False):
                width=(u-l)*count/(2*T)
                density=m.density("exp",1,l,l+width) if reverse else m.density("exp",1,u-width,u)
                v=mu[i]*(base+extra*count/(2*T))
                v[0]=mu[i,0]*base+density*extra
                return v
            lo=low_case(hit,penalty,declined)
            hi=low_case(high,surcharge,neither+low_only)
            chunks["lo"].append(lo)
            chunks["hi"].append(low_case(hit,penalty,declined,True))
            chunks["inside"].append(lo)
            chunks["high_only"].append(hi)
            chunks["pick"].append(hi if j==0 else lo)
            band[ix>>6].update(old=n,grid=cost+(0 if yes else n),high_grid=c+(0 if r[4]>1 else n),
                               fast=int(yes and cost<n),tested=int(yes),declined=declined,
                               low_counted=hit*2*T+penalty*declined,
                               high_counted=high*2*T+surcharge*(neither+low_only))
        avg={k:[fsum(v) for v in zip(*b)] for k,b in chunks.items()}
        sums=sum(band,Counter())
        check=json.loads((old/"price.json").read_bytes())["detail"]
        assert check["volume/"+a+"/exp"]["means"][1]==sums["high_counted"]/(4*M)
        assert check["dev/"+a+"/exp"]["means"][1]==sums["high_grid"]/256
        assert max(abs(v-q) for v,q in zip(avg["base"],meta["targets"][a]["lanes"]["exp"]["per_source"]["50"]))<3e-11
        prices[a]={"alloc":obj["alloc"],"bands":band,"aggregate":sums,"means":avg}
    summary={}
    for key in chunks:
        ratio=prod((b["means"][key][i]/b["means"]["base"][i])**(w/6)
                   for b in prices.values() for i,w in enumerate((.55,.30,.05)))
        if key in ("lo","hi","sample"):
            ratio*=prod(1+prices[a]["alloc"]/(65536+n) for a,n in zip(ARCH,oldsize))**.25
        summary[key]=ratio
    return {"driver":sha("price.py"),"target":sha("target.json"),"control":sha(old/"target.json"),
            "old_dev":meta["raw_sha256"],"prices":prices,"summary":summary,
            "scenario":"exp T/W/U only. Real volume, representative old cost, free extra jump. sample: same dev. lo/hi include outer and bytes. inside/high_only/pick waive both, lower placement. pick uses separate arithmetic per target hypothetically."}


if __name__=="__main__":
    d=run()
    save("price.json",d)
    print(d["summary"])
    for a,b in d["prices"].items():
        for z in [*b["bands"],b["aggregate"]]:
            m=256 if z is b["aggregate"] else 64
            print(a,z["old"]/m,z["grid"]/m,z["low_counted"]/(m*2*T),z["high_counted"]/(m*2*T))
