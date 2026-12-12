"""Tanh-only overlay. Natural frequency at fixed per-stratum development old costs."""
from fractions import Fraction as F
import gzip
import json
import math
import struct
from design import HERE,ARCH,LO,HI,S,M,adapters,sha,save,stamp


def run():
    start=stamp()
    h=json.loads((HERE/"host.json").read_bytes())
    t=json.loads((HERE/"target.json").read_bytes())
    assert sha("target.py")==t["driver"] and sha("host.json")==t["host"]
    assert all(sha(n)==v for o in t["objects"].values() for n,v in o["files"].items())
    assert sha("target.u32le.gz")==t["trace"]
    rows={r[0]:r[1:] for r in struct.iter_unpack("<5I",gzip.decompress((HERE/"target.u32le.gz").read_bytes()))}
    host,_=adapters()
    old,dev,pins=host.history()
    assert pins==h["dev"]
    factors={k:1. for k in ("sample","natural","free_outer","pick")}
    lanes={}
    size=1.
    for ai,a in enumerate(ARCH):
        obj=t["objects"][a]
        added=sum(obj["alloc"].values())
        size*=(1+added/(65536+dev.OLD[a]))**.25
        def cost(k):
            x=obj["fees"][k]
            assert len(x)==1
            return int(next(iter(x)))
        outer,miss,hit=map(cost,("outer","miss","hit"))
        groups=[[] for _ in range(3)]
        detail=[]
        totals=[]
        for w,(c,weight) in old[a,"tanh"].items():
            mag=w%S
            ans=rows[w][1]
            price=rows[w][2+ai]
            assert price==(outer if ans==0 else miss if ans==1 else hit)
            sample=price+(c if ans<2 else 0)
            j=(mag-LO)//(1<<17)+1
            if 0<=j<257:
                o,d,y=h["strata"][j]
                volume=F(o*(outer+c)+d*(miss+c)+y*hit,1<<17)
                integrated=volume-F(o*outer,1<<17)
                detail.append([w,j,c,sample,float(volume),int(ans>1)])
            else:
                assert ans==0
                volume=sample
                integrated=c
            for k,p in enumerate(weight):
                groups[k].append([p*v for v in (c,sample,float(volume),float(integrated),min(c,sample))])
        assert len(detail)==514
        for e in range(-7,-3):
            band=[q for q in detail if (q[0]>>23&255)-127==e]
            stats={}
            for label,signs in (("positive",[0]),("negative",[1]),("both",[0,1])):
                z=[r for r in band if r[0]>>31 in signs]
                assert len(z)==64*len(signs)
                means=[sum(r[k] for r in z)/len(z) for k in (2,3,4)]
                stats[label]={"n":len(z),"sample_hits":sum(r[5] for r in z),"means":means,
                              "relative":means[2]/means[0]-1}
            totals.append(stats)
            print(a,e,stats["both"])
        avgs=[sum(b["both"]["means"][j] for b in totals)/4 for j in range(3)]
        sums=[[math.fsum(x) for x in zip(*v)] for v in groups]
        for j,label in enumerate(factors,1):
            factors[label]*=math.prod((r[j]/r[0])**(weight/6) for r,weight in zip(sums,dev.W))
        lanes[a]={"added_bytes":added,"package":dev.OLD[a]+added,"fees":[outer,miss,hit],
                  "mean_over_512":avgs,"binades":totals,"group_means":sums,"paired":sorted(detail)}
        print(a,avgs,added)
    proxy={k:v*size if k in ("sample","natural") else v for k,v in factors.items()}
    print(factors,size,proxy)
    return {"start":start,"finish":stamp(),"driver":sha("price.py"),"target":sha("target.json"),
            "history":pins,"weights":dev.W,"baseline":dev.OLD,
            "meaning":"Means old/sample/natural; binades -7 through -4; paired w stratum old sample natural hit. Groups old/sample/natural/free_outer/pick. Outside and declines pay full same-word old plus trial; other functions and unmeasured factors fixed. Natural uses each 131072-word stratum's observed counts and fixed old representative. Free_outer removes bytes and outside trials only; pick grants per-word minimum with no added bytes.",
            "targets":lanes,"instructions":factors,"size_factor":size,"package_proxy":proxy}


if __name__=="__main__":
    save("price.json",run())
