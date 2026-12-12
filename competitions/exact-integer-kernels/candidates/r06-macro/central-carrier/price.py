"""Exact histogram of probes; full same-word #50 paid after a decline."""
import gzip
import json
import math
import struct
from collections import Counter
from design import HERE,LO,HI,S,ARCH,adapters,sha,save,stamp


def calc(root,old,dev):
    h=json.loads((root/"host.json").read_bytes())
    t=json.loads((root/"target.json").read_bytes())
    assert sha(root/"host.json")==t["host"] and sha(root/"target.py")==t["driver"]
    assert all(sha(root/n)==v for z in t["objects"].values() for n,v in z["files"].items())
    assert sha(root/"target.u32le.gz")==t["trace"]
    data={r[0]:r[1:] for r in struct.iter_unpack("<5I",gzip.decompress((root/"target.u32le.gz").read_bytes()))}
    factors={k:1. for k in ("dev","natural","free_outer","pick")}
    size=1.
    lanes={}
    for i,a in enumerate(ARCH):
        obj=t["objects"][a]
        added=sum(obj["alloc"].values())
        size*=(1+added/(65536+dev.OLD[a]))**.25
        def cost(k):
            u=obj["fees"][k]
            assert len(u)==1
            return int(next(iter(u)))
        outer,miss,hit=map(cost,("outer","miss","hit"))
        groups=[[] for _ in range(3)]
        detail=[]
        bands=[]
        for w,(c,weight) in old[a,"tanh"].items():
            z=data[w][1]
            p=data[w][2+i]
            assert p==(outer if z==0 else miss if z==1 else hit)
            actual=p+(c if z<2 else 0)
            j=(w%S-LO)//(1<<17)+1
            if 0<=j<129:
                o,d,y=h["strata"][j]
                vol=(o*(c+outer)+d*(c+miss)+y*hit)/(1<<17)
                free=vol-o*outer/(1<<17)
                detail.append([w,j,c,actual,vol,z>1,y/(1<<17)])
            else:
                assert z==0
                vol=actual
                free=c
            for g,m in enumerate(weight):
                groups[g].append([m*x for x in (c,actual,vol,free,min(actual,c))])
        assert len(detail)==258
        for e in (0,1):
            by={}
            for tag,signs in (("positive",[0]),("negative",[1]),("both",[0,1])):
                rows=[v for v in detail if (v[0]>>23&255)==127+e and v[0]>>31 in signs]
                n=len(rows)
                assert n==64*len(signs)
                means=[sum(v[k] for v in rows)/n for k in (2,3,4)]
                f=sum(v[6] for v in rows)/n
                assert all(c+min(outer,miss)>=hit for _,_,c,*_ in rows) or a=="rv32im"
                by[tag]={"means":means,"old_counts":dict(Counter(v[2] for v in rows)),
                         "accepted":sum(v[5] for v in rows),"natural_fraction":f,
                         "hit_price_for_parity":hit+(means[0]-means[2])/f}
            bands.append(by)
            print(root.name,a,e,by["both"])
        sums=[[math.fsum(x) for x in zip(*r)] for r in groups]
        for j,lab in enumerate(factors,1):
            factors[lab]*=math.prod((v[j]/v[0])**(p/6) for v,p in zip(sums,dev.W))
        lanes[a]={"bins":bands,"strata":sorted(detail),"groups":sums,"added":added,
                  "package":dev.OLD[a]+added,"fees":[outer,miss,hit]}
    proxy={k:f*size if k in ("dev","natural") else f for k,f in factors.items()}
    print(proxy)
    return {"target":sha(root/"target.json"),"targets":lanes,"instructions":factors,"size":size,"overall":proxy}


if __name__=="__main__":
    start=stamp()
    host,_=adapters()
    old,dev,pins=host.history()
    doc={k:calc(p,old,dev) for k,p in [("initial",HERE/"initial"),("rotated",HERE)]}
    save("price.json",{"driver":sha("price.py"),"start":start,"finish":stamp(),"paired":pins,
         "method":"Means old/sample/natural; strata w j old sample natural hit fraction. Groups old dev natural free_outer pick. Declines pay prefix + full same-word #50. Volume holds weights and old constant in the 131072-word stratum; free_outer waives size and outside trial, pick takes better observed same-word cost free. Other factors unchanged.",**doc})
