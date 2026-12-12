"""Stratum costs after actual row enablement, not flat 1/8 extrapolation."""
from collections import Counter
import gzip
import json
from math import prod,fsum

from solve import HERE,BASE,M,S,FN,ARCH,MODES,prior,digest,sha,save


def run():
    h,t=[json.loads((HERE/(n+".json")).read_bytes()) for n in ("host","target")]
    assert t["host"]==sha("host.json") and t["driver"]==sha("machine.py")
    assert all(sha(n)==v for ob in t["objects"].values() for n,v in ob["files"].items())
    raw=gzip.decompress((HERE/"trace.jsonl.gz").read_bytes())
    assert t["plain"]==digest(raw) and sha("trace.jsonl.gz")==t["trace"]
    grid={(r[0],r[1]):r for r in map(json.loads,raw.splitlines()) if r[2]}
    assert len(grid)==20184
    p=prior().base()
    dev,meta=p.helper("fused-coordinate/test.py").dev()
    m=p.helper("central-budget/screen.py")
    old=(18960,20500)
    results={}
    for k,mode in enumerate(MODES):
        fees={}
        alloc=[]
        for j,a in enumerate(ARCH):
            obj=t["objects"][mode+"-"+a]
            alloc.append(obj["alloc"])
            for f,name in enumerate(FN):
                lane=dev[a,f]
                strata=m.strata([(w,c) for w,(y,c) in lane.items()])
                mu=m.measure(strata,name,lambda f,s:None)
                def path(key):
                    ns=list(map(int,obj["paths"][name+"/"+key]))
                    assert len(ns)==1
                    return ns[0]
                bins=[Counter() for _ in range(8)]
                chunks={l:[] for l in ("base","sample","lo","hi","domain","magic","pick")}
                for i,(w,(y,n)) in enumerate(lane.items()):
                    r=grid[f,w]
                    assert r[3]==y
                    yes=bool(r[4+k])
                    c=r[6+2*j+k]
                    prev=mu[i]*n
                    paid=mu[i]*(c+(0 if yes else n))
                    chunks["base"].append(prev)
                    chunks["sample"].append(paid)
                    chunks["pick"].append(mu[i]*(min(n,c) if yes else n))
                    if not BASE<=w%S<BASE+4*M:
                        assert c==path("out") and not yes
                        for label in ("lo","hi"):
                            chunks[label].append(paid)
                        for label in ("domain","magic"):
                            chunks[label].append(prev)
                        continue
                    g=w//S
                    ix=(w%S-BASE)>>17
                    block=h["layers"][ix]
                    assert block["w"]==w%S&~131071
                    hit,miss=path("hit"+str(g)),path("miss"+str(g))
                    assert c==(hit if yes else miss)
                    loss=131072-block["hits"][k][2*f+g]
                    penalty=n+miss-hit
                    assert penalty>=0
                    l,u=strata[i][4]
                    width=(u-l)*loss/131072
                    for label,x,z in (("lo",u-width,u),("hi",l,l+width)):
                        val=mu[i]*(hit+loss*penalty/131072)
                        val[0]=mu[i,0]*hit+penalty*m.density(name,g,x,z)
                        chunks[label].append(val)
                        if label=="lo":
                            chunks["domain"].append(val)
                    chunks["magic"].append(mu[i]*hit)
                    bins[g*4+ix//64].update(old=n,grid=c+(0 if yes else n),fast=int(yes and c<n),
                                            counted=hit*131072+penalty*loss)
                avg={l:[fsum(v) for v in zip(*z)] for l,z in chunks.items()}
                assert max(abs(u-v) for u,v in zip(avg["base"],meta["targets"][a]["lanes"][name]["per_source"]["50"]))<4e-11
                fees[a+"/"+name]={"bands":bins,"means":avg}
        summary={}
        for key in chunks:
            b=prod((r["means"][key][i]/r["means"]["base"][i])**(weight/6)
                   for r in fees.values() for i,weight in enumerate((.55,.30,.05)))
            size=old if key in ("base","domain","pick") else (8192,8192) if key=="magic" else [x+y for x,y in zip(old,alloc)]
            v=b*prod((65536+x)/(65536+y) for x,y in zip(size,old))**.25
            summary[key]={"instruction":b,"bytes":size,"ratio":v}
        results[mode]={"lanes":fees,"summary":summary}
    return {"driver":sha("price.py"),"target":sha("target.json"),"dev":meta["raw_sha256"],
            "model":"base #50. T/W/U only; sample same word, lo/hi actual volume with Typical misses at ends. domain lo without outer or new bytes; magic all hit, free outer, 8KiB entire. pick free per-word.",
            "cases":results}


if __name__=="__main__":
    d=run()
    save("price.json",d)
    for k,v in d["cases"].items():
        print(k,{q:round(r["ratio"],6) for q,r in v["summary"].items()})
        for a,r in v["lanes"].items():
            b=sum(r["bands"],Counter())
            print(a,b["old"]/512,b["counted"]/(8*M),b["fast"])
