"""Price successful returns, guard misses, blank rows, and outer calls separately."""
from collections import Counter
import gzip
import json
from math import fsum,prod

from synth import HERE,LO,M,T,ARCH,sha,digest,base,save
from lift import MODES


def run():
    host,t=[json.loads((HERE/(n+".json")).read_bytes()) for n in ("host","target")]
    assert t["driver"]==sha("machine.py") and t["host"]==sha("host.json")
    assert all(sha(n)==v for ob in t["objects"].values() for n,v in ob["files"].items())
    src=gzip.decompress((HERE/"trace.jsonl.gz").read_bytes())
    assert digest(src)==t["plain"] and sha("trace.jsonl.gz")==t["trace"]
    grid={r[0]:r for r in map(json.loads,src.splitlines()) if r[1]}
    h=base()
    dev,meta=h.helper("fused-coordinate/test.py").dev()
    m=h.helper("central-budget/screen.py")
    oldsize=(18960,20500)
    results={}
    for k,mode in enumerate(MODES):
        rates={}
        for j,a in enumerate(ARCH):
            desc=t["objects"][mode+"-"+a]
            def fee(label):
                fees=list(map(int,desc["paths"][label]))
                assert len(fees)==1
                return fees[0]
            lane=dev[a,0]
            strata=m.strata([(w,n) for w,(y,n) in lane.items()])
            mu=m.measure(strata,"exp",lambda f,s:None)
            stats=Counter()
            groups={q:[] for q in ("base","sample","lo","hi","domain","all_free_miss")}
            for i,(w,(y,n)) in enumerate(lane.items()):
                r=grid[w]
                yes=bool(r[3+k])
                cost=r[6+3*j+k]
                assert y==r[2]
                prev=mu[i]*n
                paid=mu[i]*(cost+(0 if yes else n))
                groups["base"].append(prev)
                groups["sample"].append(paid)
                if not LO<=w<LO+M:
                    assert not yes and cost==fee("out")
                    for key in ("lo","hi"):
                        groups[key].append(paid)
                    for key in ("domain","all_free_miss"):
                        groups[key].append(prev)
                    continue
                g=(w-LO)//(4*T)
                pair=host["counts"][k][2*g:2*g+2]
                prices=[]
                for count in pair:
                    if count:
                        prices.extend(((fee("hit"),count),(fee("guard")+n,2*T-count)))
                    else:
                        prices.append((fee("blank")+n,2*T))
                total=sum(x*y for x,y in prices)
                stats.update(old=n,grid=cost+(0 if yes else n),sample_hits=int(yes),volume=total,
                             faster=int(yes and cost<n))
                l,u=strata[i][4]
                for name,reverse in (("lo",False),("hi",True)):
                    v=mu[i]*(total/(4*T))
                    x=l
                    v[0]=0.
                    for bill,count in sorted(prices,reverse=reverse):
                        z=x+(u-l)*count/(4*T)
                        v[0]+=m.density("exp",1,x,z)*bill
                        x=z
                    assert x==u
                    groups[name].append(v)
                    if name=="lo":
                        groups["domain"].append(v)
                groups["all_free_miss"].append(mu[i]*fee("hit"))
            avg={q:[fsum(z) for z in zip(*rows)] for q,rows in groups.items()}
            assert max(abs(x-y) for x,y in zip(avg["base"],meta["targets"][a]["lanes"]["exp"]["per_source"]["50"]))<3e-11
            rates[a]={"means":avg,"size":desc["alloc"],"band":dict(stats),"equal":stats["volume"]/M}
        results[mode]=rates
    summary={}
    for m,r in results.items():
        prices={}
        for key in groups:
            factor=prod((v["means"][key][i]/v["means"]["base"][i])**(ex/6)
                        for v in r.values() for i,ex in enumerate((.55,.30,.05)))
            if key in ("sample","lo","hi"):
                factor*=prod(1+r[a]["size"]/(65536+b) for a,b in zip(ARCH,oldsize))**.25
            prices[key]=factor
        summary[m]=prices
    return {"driver":sha("price.py"),"target":sha("target.json"),"history":meta["raw_sha256"],
            "model":"sample and volume lo/hi: overlay. domain: volume lo waiving outside and size. all_free_miss: pay hits on every domain word, waive outer and size. Hard and tail held.",
            "summary":summary,"rates":results}


if __name__=="__main__":
    d=run()
    save("price.json",d)
    for k,r in d["rates"].items():
        print(k,[(v["band"],v["equal"]) for v in r.values()],d["summary"][k])
