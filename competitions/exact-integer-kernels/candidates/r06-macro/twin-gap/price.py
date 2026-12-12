"""Reprice three signs from the measured joint partition including both shifted fringes."""
from collections import Counter
from math import fsum,prod
import gzip
import json
from synth import HERE,BASE,M,S,T,N,FN,ARCH,helper,sha,digest,save
from host import LO,L


def main():
    h,t=[json.loads((HERE/(n+".json")).read_bytes()) for n in ("host","target")]
    assert t["driver"]==sha("target.py") and t["host"]==sha("host.json")
    assert all(sha(n)==v for obj in t["objects"].values() for n,v in obj["files"].items())
    data=gzip.decompress((HERE/"trace.jsonl.gz").read_bytes())
    assert sha("trace.jsonl.gz")==t["trace"] and digest(data)==t["plain"]
    grid={(r[0],r[1]):r for r in map(json.loads,data.splitlines()) if r[2]}
    assert len(grid)==13456
    src=helper("payload-base/synth.py")
    dev,meta=src.helper("fused-coordinate/test.py").dev()
    m=src.helper("central-budget/screen.py")
    results={}
    size=1.
    tab=(HERE/"bank.bin").read_bytes()
    for j,a in enumerate(ARCH):
        target=t["objects"][a]
        size*=(1+target["alloc"]/(65536+(18960,20500)[j]))**.25
        for f,name in enumerate(FN):
            lane=dev[a,f+1]
            strata=m.strata([(w,n) for w,(_,n) in lane.items()])
            wt=m.measure(strata,name,lambda f,s:None)
            def fee(label):
                k=list(map(int,target["paths"][name+"/"+label]))
                assert len(k)==1
                return k[0]
            out,blank,guard,hit=map(fee,("out","blank","guard","hit"))
            bands=[Counter() for _ in range(4)]
            total={key:[] for key in ("base","dev","lo","hi","inside","all_hit","no_math")}
            for i,(w,(y,n)) in enumerate(lane.items()):
                r=grid[f,w]
                z=(w%S)+M if f else w
                answer,rate=r[4],r[5+j]
                k=(z-BASE)//(2*T)
                active=0<=k<N
                reason="out" if not active else "hit" if answer>1 else "blank" if not any(tab[8*k:8*k+8]) else "guard"
                assert r[3]==y and bool(answer)==active and rate==fee(reason)
                sample=rate+(0 if answer>1 else n)
                base=wt[i]*n
                total["base"].append(base)
                total["dev"].append(wt[i]*sample)
                idx=(z-LO)//L
                if not 0<=idx<len(h["layers"]):
                    assert reason=="out"
                    for label in ("lo","hi"):
                        total[label].append(wt[i]*sample)
                    for label in ("inside","all_hit","no_math"):
                        total[label].append(base)
                    continue
                start,outer,empty,sp,tp,ok,*_=h["layers"][idx]
                assert start==z&-L and empty%T==0 and blank<=guard
                # On a live row the two bias bands are disjoint, so a
                # simultaneous rejection is exactly an all-zero entry.
                zeros=sum(max(0,min(start+L,BASE+2*T*(k+1))-max(start,BASE+2*T*k))
                          for k in range(N) if not any(tab[8*k:8*k+8]))
                assert zeros==empty
                good=ok+(tp if f else sp)
                bad=sp if f else tp
                assert outer+empty+good+bad==L
                l,u=strata[i][4]
                def estimate(waive=False,reverse=False):
                    options=[(n+(0 if waive else out),outer),(n+blank,empty),(n+guard,bad),(hit,good)]
                    mean=sum(c*cnt for c,cnt in options)/L
                    rates=wt[i]*mean
                    x=l
                    rates[0]=0
                    for c,cnt in sorted(options,reverse=reverse):
                        end=x+(u-l)*cnt/L
                        rates[0]+=c*m.density(name,w>>31,x,end)
                        x=end
                    assert x==u
                    return rates,mean
                lo,mean=estimate()
                total["lo"].append(lo)
                total["hi"].append(estimate(reverse=True)[0])
                total["inside"].append(estimate(True)[0])
                total["all_hit"].append(wt[i]*hit)
                # Counterfactual: no arithmetic or unpack for B, treat every
                # stratum with even a fringe as covered; not a measured price.
                total["no_math"].append(wt[i]*(hit-12))
                bands[start//M-127].update(base=n,sample=sample,count=1,hits=good,
                                           full=mean,normal=wt[i,0],cheaper=int(sample<n))
            avg={k:[fsum(v) for v in zip(*s)] for k,s in total.items()}
            assert max(abs(x-y) for x,y in zip(avg["base"],meta["targets"][a]["lanes"][name]["per_source"]["50"]))<3e-11
            agg=sum(bands,Counter())
            assert agg["count"]==249*(1+f)
            results[a+"/"+name]={"means":avg,"bands":bands,"all":agg,
                                  "local":[agg[k]/agg["count"] for k in ("base","sample","full")]}
    ratios={}
    for key in total:
        cost=prod((r["means"][key][i]/r["means"]["base"][i])**(power/6)
                  for r in results.values() for i,power in enumerate((.55,.30,.05)))
        ratios[key]=cost*(size if key in ("dev","lo","hi") else 1)
    return {"driver":sha("price.py"),"target":sha("target.json"),"source":meta["raw_sha256"],
            "scenario":"Three projections. T/W/U only. dev actual; lo/hi measured branch counts, endpoint placement and old rate per layer; inside waive outside and size; all_hit and no_math force success including fringe, latter refunds 12 diagnostic instructions.",
            "results":results,"size":size,"ratios":ratios}


if __name__=="__main__":
    d=main()
    save("price.json",d)
    print(d["ratios"])
    for k,v in d["results"].items():
        print(k,v["local"],v["all"]["cheaper"],v["all"]["normal"])
