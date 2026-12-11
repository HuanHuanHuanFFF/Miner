"""Use exact per-stratum rejection volumes to audit the sparse same-word comparison."""
from collections import Counter
import gzip
import json
from math import fsum,prod

from synth import HERE,LO,ARCH,MODES,parent,sha,digest,save


def run():
    p=parent()
    m=p.helper("central-budget/screen.py")
    ds,src=p.helper("fused-coordinate/test.py").dev()
    oldsize=(18960,20500)
    t,u=[json.loads((HERE/(f+".json")).read_bytes()) for f in ("target","full")]
    assert u["host"]==t["host"]==sha("host.json")
    assert u["driver"]==sha("full.py") and t["driver"]==sha("trial.py")
    assert all(sha(n)==z for r in t["objects"].values() for n,z in r["files"].items())
    raw=gzip.decompress((HERE/"trace.jsonl.gz").read_bytes())
    assert digest(raw)==t["plain"] and sha("trace.jsonl.gz")==t["trace"]
    grid={r[0]:r for r in map(json.loads,raw.splitlines()) if r[1]}
    assert len(grid)==6728 and len(u["groups"])==128
    cases={}
    for k,mode in enumerate(MODES):
        prices={}
        factor=[]
        for j,a in enumerate(ARCH):
            desc=t["objects"][mode+"-"+a]
            factor.append((1+desc["alloc"]/(65536+oldsize[j]))**.25)
            # Each path has exactly one empirical price for both outcomes of
            # the arithmetic guard, within a fixed input binade.
            def path(key):
                vals=list(map(int,desc["paths"][key]))
                assert len(vals)==1
                return vals[0]
            sums=[Counter() for _ in range(k+1)]
            lanes=ds[a,0]
            strata=m.strata([(w,n) for w,(y,n) in lanes.items()])
            mu=m.measure(strata,"exp",lambda f,s:None)
            buckets={key:[] for key in ("base","sample","volume_lo","volume_hi","domain_lo","domain_hi","pick")}
            used=set()
            for idx,(w,(v,n)) in enumerate(lanes.items()):
                r=grid[w]
                assert r[2]==v
                hit=bool(r[3+k])
                fee=r[5+2*j+k]
                weight=mu[idx]
                p0=weight*n
                p1=weight*(fee+(0 if hit else n))
                buckets["base"].append(p0)
                buckets["sample"].append(p1)
                buckets["pick"].append(weight*min(n,fee if hit else n))
                if not LO<=w<LO+(1<<(23+k)):
                    assert not hit and fee==path("outside")
                    for side in ("lo","hi"):
                        buckets["volume_"+side].append(p1)
                        buckets["domain_"+side].append(p0)
                    continue
                band=(w-LO)>>23
                ix=(w-LO)>>17
                assert ix not in used
                used.add(ix)
                start,miss,yes,_=u["groups"][ix]
                assert int(start,16)==w&~131071 and miss+yes==131072
                base=path("hit"+str(band))
                decline=path("decline"+str(band))
                assert fee==(base if hit else decline)
                penalty=decline+n-base
                assert penalty>=0
                # Typical density is decreasing. For any set of this mass,
                # the two extremo placements bound the prescribed integral.
                l,h=strata[idx][4]
                width=(h-l)*miss/131072
                low=m.density("exp",1,h-width,h)
                high=m.density("exp",1,l,l+width)
                assert low<=high+1e-16
                for side,bound in (("lo",low),("hi",high)):
                    cost=weight*(base+penalty*(miss/131072))
                    cost[0]=weight[0]*base+penalty*bound
                    buckets["volume_"+side].append(cost)
                    buckets["domain_"+side].append(cost)
                sums[band].update(sampled=1,accepted=int(hit),sample_old=n,
                                  sampled_new=fee+(0 if hit else n),full_words=131072,
                                  full_hits=yes,estimated_old=n*131072,estimated_new=base*131072+penalty*miss,
                                  typical_mass=weight[0],old_typical=weight[0]*n,
                                  low_typical=weight[0]*base+low*penalty,high_typical=weight[0]*base+high*penalty)
            assert len(used)==64*(k+1)
            mean={key:[fsum(x) for x in zip(*rows)] for key,rows in buckets.items()}
            assert max(abs(x-y) for x,y in zip(mean["base"],src["targets"][a]["lanes"]["exp"]["per_source"]["50"]))<3e-11
            details=[]
            for row in sums:
                n=row["full_words"]
                details.append({"counts":dict(row),"uniform_costs":[row["estimated_old"]/n,row["estimated_new"]/n],
                                "typical_costs":[row[k]/row["typical_mass"] for k in ("old_typical","low_typical","high_typical")]})
            prices[a]={"groups":mean,"bands":details}
        results={}
        for case in ("sample","volume_lo","volume_hi","domain_lo","domain_hi","pick"):
            ratio=prod((d["groups"][case][j]/d["groups"]["base"][j])**(ex/6)
                       for d in prices.values() for j,ex in enumerate((.55,.30,.05)))
            results[case]={"instructions":ratio,"with_overlay":ratio*prod(factor)}
        cases[mode]={"per_target":prices,"summary":results}
    return {"driver":sha("price.py"),"source":src["raw_sha256"],"target":sha("target.json"),"full":sha("full.json"),
            "model":"only exp T/W/U change; declines pay same stratum old without extra jump. "
                    "sample uses same inputs; volume reuses only old per-stratum prices, replaces hit rates, "
                    "bounds Typical by end placement. domain waives outside trial; pick grants same-word oracle.",
            "cases":cases}


if __name__=="__main__":
    d=run()
    save("price.json",d)
    for n,v in d["cases"].items():
        print(n,{k:round(t["with_overlay"],7) for k,t in v["summary"].items()})
        for a,b in v["per_target"].items():
            print(a,[(x["uniform_costs"],x["typical_costs"]) for x in b["bands"]])
