"""Count actual signed-bin costs and reprice an idealized extension to central raw words."""
from collections import Counter
import gzip
import json
from math import prod,fsum
from models import HERE,FN,ARCH,MODES,digest,sha,parent,save


def run():
    p=parent()
    control,meta=p.helper("fused-coordinate/test.py").dev()
    weights=p.helper("central-budget/screen.py")
    old=(18960,20500)
    t=json.loads((HERE/"target.json").read_bytes())
    assert t["driver"]==sha("target.py") and t["host"]==sha("host.json")
    assert all(sha(n)==z for obj in t["objects"].values() for n,z in obj["files"].items())
    raw=gzip.decompress((HERE/"trace.jsonl.gz").read_bytes())
    assert digest(raw)==t["plain"] and sha("trace.jsonl.gz")==t["trace"]
    seen={(r[0],r[1]):r for r in map(json.loads,raw.splitlines()) if r[2]}
    assert len(seen)==20184
    cases={}
    for k,mode in enumerate(MODES):
        size,prices=[],{}
        for i,arch in enumerate(ARCH):
            obj=t["objects"][mode+"-"+arch]
            size.append(sum(obj["alloc"].values()))
            for f,fn in enumerate(FN):
                src=control[arch,f]
                hist=[(w,n) for w,(y,n) in src.items()]
                mu=weights.measure(weights.strata(hist),fn,lambda f,s:None)
                low=min(map(int,obj["paths"][fn+":hit"]))
                by=[Counter(),Counter()]
                allvalues=[]
                for w,(y,n) in src.items():
                    r=seen[f,w]
                    assert r[3]==y
                    hit=bool(r[4+k])
                    fee=r[6+2*i+k]
                    active=(w>>23&255)==127
                    central=122<=(w>>23&255)<131
                    if active:
                        by[w>>31].update(n=1,hits=int(hit),old=n,attempt=fee,closed=fee+(0 if hit else n),
                                         hit_old=n*hit,hit_new=fee*hit,faster=int(hit and n>fee))
                    allvalues.append((n,fee+(0 if hit else n),fee+(0 if hit else n) if active else n,
                                      min(fee,n) if hit else n,low if central else n))
                means=[[fsum(row[j]*col for row,col in zip(mu,v)) for j in range(3)]
                       for v in zip(*allvalues)]
                assert [v["n"] for v in by]==[64,64]
                assert all(abs(u-v)<3e-11 for u,v in
                           zip(means[0],meta["targets"][arch]["lanes"][fn]["per_source"]["50"][:3]))
                prices[arch+"/"+fn]={"plus_minus":by,"means":means,"best":low}
        summary={}
        for j,s in enumerate(("overlay","free_outside","free_pick","all_central_hits"),1):
            instr=prod((v["means"][j][g]/v["means"][0][g])**(ex/6)
                       for v in prices.values() for g,ex in enumerate((.55,.30,.05)))
            charged=[a+b for a,b in zip(old,size)] if j==1 else list(old) if j==3 else [8192]*2
            factor=prod((65536+b)/(65536+a) for a,b in zip(old,charged))**.25
            summary[s]={"instr":instr,"bytes":charged,"ratio":factor*instr}
        cases[mode]={"new_alloc":size,"summary":summary,"lanes":prices}
    return {"driver":sha("price.py"),"target":sha("target.json"),"historical_dev":meta["raw_sha256"],
            "order":"old,overlay,free_outside,free_pick,all_central_hits; each typical wide uniform",
            "scope":"transfers free; Hard and tail neutral; all_central_hits overwrites e=-5..3 prices with lowest success",
            "cases":cases}


if __name__=="__main__":
    obj=run()
    save("price.json",obj)
    for n,r in obj["cases"].items():
        print(n,{k:round(v["ratio"],6) for k,v in r["summary"].items()})
        for k,l in r["lanes"].items():
            print(k,[(v["hits"],v["faster"],v["closed"]-v["old"]) for v in l["plus_minus"]])
