"""Allow arbitrary placement of required misses within each 1M-word row."""
from collections import defaultdict
from math import fsum,prod
import json
import struct

from screen import HERE,M,FN,ARCH,N,S,helper,sha,save

DOM=((102,134),(103,134),(115,131))
OLD=(18960,20500)


def run(override=None):
    proof=json.loads((HERE/"screen.json").read_bytes())
    assert proof["driver"]==sha("screen.py")
    front=HERE.parent/"packed-front"
    assert sha(front/"full.json")=="2a89eb4cc6fc91ea469a7400083dbc6c65dc2ee8d031a8a2deaf76afd6b9774f"
    h=json.loads((front/"full.json").read_bytes())
    assert sha(front/"full.bin")==h["trace"]
    stream=iter(struct.iter_unpack("<IIB",(front/"full.bin").read_bytes()))
    p=helper()
    dev,meta=p.helper("fused-coordinate/test.py").dev()
    m=p.helper("central-budget/screen.py")
    caps={(g,w):(l,r) for g,w,l,r in (proof["caps"] if override is None else override)}
    rows={}
    for f,fn in enumerate(FN):
        for j,a in enumerate(ARCH):
            obj=h["targets"][fn+"/"+a]
            def fee(key):
                prices=list(map(int,obj["paths"][key]))
                assert len(prices)==1
                return prices[0]
            hit,miss=fee("hit"),fee("miss")
            lane=dev[a,f]
            ordered=sorted(lane)
            strata=m.strata([(w,lane[w][1]) for w in ordered])
            mu=m.measure(strata,fn,lambda f,s:None)
            base=[]
            allhit=[]
            active=[]
            per=defaultdict(list)
            for idx,w in enumerate(ordered):
                x,q,n=next(stream)
                assert x==w
                old=lane[w][1]
                e=w%S//M
                live=DOM[f][0]<=e<DOM[f][1]
                base.append(mu[idx]*old)
                allhit.append(mu[idx]*(hit if live else n))
                active.append(mu[idx]*live)
                if 122<=e<131:
                    assert live and n==(hit if q&30 else miss)
                    g=min(2*f+w//S,4)
                    root=w%S//N*N
                    per[w//S,g,root].append((old,strata[idx][4]))
            assert len(per)==144 and all(len(v)==8 for v in per.values())
            means=[list(map(fsum,zip(*v))) for v in (base,allhit,active)]
            assert max(abs(x-y) for x,y in zip(means[0],meta["targets"][a]["lanes"][fn]["per_source"]["50"]))<4e-11
            surcharge=[]
            for k in (0,1):
                groups=[]
                for (sign,g,w),items in per.items():
                    lost=caps[g,w][k]
                    cheapest=min(old for old,_ in items)
                    # Uniform/Wide cannot concentrate more than the actual fraction.
                    # For the normal density all losses may move to the high end,
                    # even if the cheapest old cost occurs at the opposite end.
                    low=items[0][1][0]
                    high=items[-1][1][1]
                    masses=[m.density(fn,sign,high-(high-low)*lost/N,high),lost/N/(78*8),lost/N/(512*8)]
                    delta=miss+cheapest+1-hit
                    assert delta>0
                    groups.append([x*delta for x in masses])
                surcharge.append(list(map(fsum,zip(*groups))))
            rows[fn+"/"+a]={"means":means,"loss":surcharge}
    assert next(stream,None) is None
    def bill(k,cost,sizes):
        points=[]
        for r in rows.values():
            old,allhit,live=r["means"]
            extra=[0,0,0] if k==-1 else r["loss"][k]
            for a,b,l,x,w in zip(old,allhit,live,extra,(.55,.30,.05)):
                points.append(((b+cost*l+x)/a)**(w/6))
        return prod(points)*prod((65536+n)/(65536+b) for n,b in zip(sizes,OLD))**.25
    records={}
    for k,name in ((-1,"ideal"),(0,"guard"),(1,"strict")):
        for size,key in ((h["prices"]["front"]["bytes"],"front"),([8192]*2,"8K"),
                         ([x+y for x,y in zip(h["prices"]["front"]["bytes"],OLD)],"overlay")):
            records[name+"/"+key]={i:bill(k,i,size) for i in (0,4,6,8)}
    return {"driver":sha("price.py"),"front":sha(front/"full.json"),"screen":sha("screen.json"),
            "grid":meta["raw_sha256"],"scenario":"T/W/U, all active pay extra. Required losses only in e=-5..3 pay measured miss +1+ minimum old in row instead of hit. Other active free to succeed. Hard and tail held.",
            "prices":records,"lanes":rows}


if __name__=="__main__":
    d=run()
    save("price.json",d)
    print({k:[round(v,6) for v in t.values()] for k,t in d["prices"].items()})
