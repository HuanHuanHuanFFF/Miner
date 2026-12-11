"""Same-word paired history and a deliberately favorable extension scenario."""
import json
import gzip
import math
from collections import Counter

from synth import ARCH,FN,N,S,START,HERE,helper,digest,sha,save


def run():
    h=helper("fused-coordinate/test.py")
    m=helper("central-budget/screen.py")
    d,meta=h.dev()
    oldsize=(18960,20500)
    host=json.loads((HERE/"host.json").read_bytes())
    t=json.loads((HERE/"target.json").read_bytes())
    assert t["driver"]==sha("machine.py") and t["host"]==sha("host.json")
    assert all(sha(n)==v for r in t["objects"].values() for n,v in r["files"].items())
    raw=gzip.decompress((HERE/"trace.jsonl.gz").read_bytes())
    assert digest(raw)==t["plain"] and sha("trace.jsonl.gz")==t["trace"]
    rows={(v[0],v[1]):v for v in map(json.loads,raw.splitlines())}
    assert len(rows)==t["rows"]
    grid={k for k,r in rows.items() if r[2]}
    assert len(grid)==host["development"]
    natural={}
    for f,name in enumerate(FN):
        for sign in range(2):
            controls=[v for k,v in host["per_row"].items()
                      if k.startswith(name+":") and int(k.split(":")[1],16)>>31 == sign]
            total=list(map(sum,zip(*controls)))
            assert sum(total)==1<<23
            natural[name,sign]=[(total[1]+total[3])/(1<<23),(total[2]+total[3])/(1<<23)]
    all_cases={}
    for label,pair in (("full",(0,0)),("split",(1,1)),("oracle_per_arch",(0,1))):
        added=[]
        lanes={}
        prices={}
        for ai,(a,mode) in enumerate(zip(ARCH,pair)):
            obj=t["objects"][("split-" if mode else "full-")+a]
            added.append(sum(obj["sections"].values()))
            for f,name in enumerate(FN):
                v=[(w,c) for w,(y,c) in d[a,f].items()]
                rs=m.strata(v)
                weights=m.measure(rs,name,lambda f,s:None)
                def means(x):
                    return [math.fsum(weights[:,i]*x) for i in range(3)]
                price=obj["fees"]
                minhot=price[name+":hit"]["min"]
                minmiss=price[name+":guard"]["min"]
                used=[]
                for w,n in v:
                    r=rows[f,w]
                    assert (f,w) in grid and r[3]==d[a,f][w][0]
                    active=(w>>23&255)==127
                    central=122<=(w>>23&255)<131
                    hit=bool(r[4+mode])
                    assert not hit or active
                    cost=r[6+2*ai+mode]
                    freq=natural[name,w>>31][mode]
                    if active:
                        used.append((w,n,hit,cost))
                    p=prices.setdefault((a,name),{k:[] for k in
                        ("base","overlay","free_outside","pick","extend","all_min","raw_only")})
                    p["base"].append(n)
                    p["overlay"].append(cost+(0 if hit else n))
                    p["free_outside"].append((cost if active else 0)+(0 if hit else n))
                    p["pick"].append(min(cost,n) if hit else n)
                    p["extend"].append(freq*minhot+(1-freq)*(minmiss+n) if central else n)
                    p["all_min"].append(minhot if central else n)
                    p["raw_only"].append(minhot if active else n)
                hits=[r for r in used if r[2]]
                assert len(used)==128
                averages={k:means(p) for k,p in prices[a,name].items()}
                base=meta["targets"][a]["lanes"][name]["per_source"]["50"]
                assert max(abs(x-y) for x,y in zip(averages["base"],base))<3e-11
                lanes[a+"/"+name]={"n":len(used),"hits":len(hits),
                    "faster":sum(c<n for w,n,ok,c in hits),
                    "average_50_same_hits":sum(n for w,n,ok,c in hits)/len(hits),
                    "average_new_same_hits":sum(c for w,n,ok,c in hits)/len(hits),
                    "hit_path":dict(Counter(c for w,n,ok,c in hits)),
                    "minhot":minhot,"minmiss":minmiss,"means":averages}
        summary={}
        for key in ("overlay","free_outside","pick","extend","all_min","raw_only"):
            sizes=[q+r for q,r in zip(oldsize,added)] if key=="overlay" else [8192,8192]
            instruction=math.prod((r["means"][key][i]/r["means"]["base"][i])**(weight/6)
                           for r in lanes.values() for i,weight in enumerate((.55,.30,.05)))
            size=math.prod((65536+b)/(65536+o) for b,o in zip(sizes,oldsize))**.25
            summary[key]={"size":sizes,"instruction":instruction,"ratio":size*instruction}
        all_cases[label]={"lanes":lanes,"summary":summary}
    return {"driver":sha("price.py"),"target":sha("target.json"),"inputs":meta["raw_sha256"],
            "note":"Hard/tail equal; overlay probe text,data plus old and declines pay full same-word old. Other scenarios charge 8KiB whole, no outside surcharge. extend uses per-chart observed frequencies and minimum costs on exponent -5..3; all_min grants all those hits; raw_only grants all e=0; pick gifts per-word minimum.",
            "rates":{n+":"+str(s):v for (n,s),v in natural.items()},"cases":all_cases}


if __name__=="__main__":
    r=run()
    save("price.json",r)
    for k,case in r["cases"].items():
        print(k,{s:round(v["ratio"],6) for s,v in case["summary"].items()})
        if k=="oracle_per_arch":
            for name,q in case["lanes"].items():
                print(name,q["hits"],q["faster"],q["minhot"],q["minmiss"],round(q["average_50_same_hits"],2))
