"""Price all signed lanes, and quantify the value of eliminating hot arithmetic."""
from collections import Counter
import gzip
import json
from math import fsum,prod

from synth import HERE,BASE,M,S,T,FN,ARCH,sha,save,base,digest


def run():
    h,t=[json.loads((HERE/(n+".json")).read_bytes()) for n in ("host","target")]
    assert t["host"]==sha("host.json") and t["driver"]==sha("machine.py")
    assert all(sha(n)==v for obj in t["objects"].values() for n,v in obj["files"].items())
    raw=gzip.decompress((HERE/"trace.jsonl.gz").read_bytes())
    assert sha("trace.jsonl.gz")==t["trace"] and digest(raw)==t["plain"]
    grid={(r[0],r[1]):r for r in map(json.loads,raw.splitlines()) if r[2]}
    assert len(grid)==20184
    p=base()
    old,meta=p.helper("fused-coordinate/test.py").dev()
    m=p.helper("central-budget/screen.py")
    budget=(18960,20500)
    lanes={}
    for j,a in enumerate(ARCH):
        obj=t["objects"][a]
        for f,name in enumerate(FN):
            control=old[a,f]
            strata=m.strata([(w,n) for w,(y,n) in control.items()])
            mu=m.measure(strata,name,lambda f,s:None)
            def path(key):
                fees=list(map(int,obj["paths"][name+"/"+key]))
                assert len(fees)==1
                return fees[0]
            stats=[Counter() for i in range(6)]
            groups={k:[] for k in ("old","sample","volume_min","volume_max","free_outside",
                                    "free_guard","waive_math","free_pick")}
            for q,(w,(y,n)) in enumerate(control.items()):
                r=grid[f,w]
                hit=bool(r[4])
                cost=r[5+j]
                b=mu[q]*n
                paid=mu[q]*(cost+(0 if hit else n))
                groups["old"].append(b)
                groups["sample"].append(paid)
                groups["free_pick"].append(mu[q]*(min(n,cost) if hit else n))
                if not BASE<=w%S<BASE+3*M:
                    assert not hit and cost==path("out")
                    for key in ("volume_min","volume_max"):
                        groups[key].append(paid)
                    for key in ("free_outside","free_guard","waive_math"):
                        groups[key].append(b)
                    continue
                sign=w>>31
                yes,no=[path(key+str(sign)) for key in ("hit","miss")]
                assert cost==(yes if hit else no) and y==r[3] and no+n>=yes
                i=(w%S-BASE)//(2*T)
                layer=h["by_layer"][i]
                assert layer["start"]<=w%S<layer["start"]+2*T
                good=layer["h"][2*f+sign]
                miss=2*T-good
                penalty=no+n-yes
                stats[3*sign+i//64].update(old=n,grid=cost+(0 if hit else n),hits=good,
                                             faster=int(hit and cost<n),total_est=2*T*yes+miss*penalty)
                l,u=strata[q][4]
                gap=(u-l)*miss/(2*T)
                for key,start,end in (("volume_min",u-gap,u),("volume_max",l,l+gap)):
                    bill=mu[q]*(yes+penalty*miss/(2*T))
                    bill[0]=mu[q,0]*yes+penalty*m.density(name,sign,start,end)
                    groups[key].append(bill)
                    if key=="volume_min":
                        groups["free_outside"].append(bill)
                groups["free_guard"].append(mu[q]*yes)
                # Favorable scenario: waive all four multiplies, all four additions,
                # four shifts and the two RV / one Thumb halfword extractions.
                groups["waive_math"].append(mu[q]*(yes-(14 if not j else 13)))
            avg={k:[fsum(v) for v in zip(*values)] for k,values in groups.items()}
            assert max(abs(v-q) for v,q in zip(avg["old"],meta["targets"][a]["lanes"][name]["per_source"]["50"]))<4e-11
            lanes[a+"/"+name]={"means":avg,"bands":stats}
    totals={}
    for k in groups:
        b=prod((r["means"][k][i]/r["means"]["old"][i])**(ex/6) for r in lanes.values()
               for i,ex in enumerate((.55,.30,.05)))
        charged=list(budget)
        if k in ("sample","volume_min","volume_max"):
            charged=[budget[i]+t["objects"][a]["alloc"] for i,a in enumerate(ARCH)]
        if k in ("free_guard","waive_math"):
            charged=[8192,8192]
        ratio=b*prod((65536+u)/(65536+v) for u,v in zip(charged,budget))**.25
        totals[k]={"instructions":b,"bytes":charged,"proxy":ratio}
    return {"driver":sha("price.py"),"target":sha("target.json"),"history":meta["raw_sha256"],
            "scenario":"sample: same dev words; volume_min/max: exact counts, old prices held per stratum and Typical misses at endpoints. free_outside: waive outer and bytes. free_guard/waive_math assume all hit, waived outer, whole 8KiB package. Hard and tail held.",
            "lanes":lanes,"summary":totals}


if __name__=="__main__":
    d=run()
    save("price.json",d)
    print({k:round(r["proxy"],7) for k,r in d["summary"].items()})
    for name,row in d["lanes"].items():
        z=sum(row["bands"],Counter())
        print(name,round(z["old"]/384,4),round(z["total_est"]/(6*M),4),z["faster"])
