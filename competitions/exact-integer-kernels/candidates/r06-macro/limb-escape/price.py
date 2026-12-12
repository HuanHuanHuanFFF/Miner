"""Same-word paired costs and exact front-population replacement in each stratum."""
from fractions import Fraction as F
import gzip
import json
import math
import struct

from design import HERE,BASE,FN,M,ARCH,sha,save,host,stamp


def run():
    start=stamp()
    c=json.loads((HERE/"host.json").read_bytes())
    t=json.loads((HERE/"target.json").read_bytes())
    assert t["host"]==sha("host.json") and t["driver"]==sha("target.py")
    assert all(sha(n)==v for obj in t["objects"].values() for n,v in obj["files"].items())
    assert t["trace"]==sha("target.u32le.gz")
    raw=gzip.decompress((HERE/"target.u32le.gz").read_bytes())
    data={(f,w):(z,r,m) for f,w,_,z,r,m in struct.iter_unpack("<6I",raw)}
    assert len(data)*2==t["calls"]
    old,h,pins=host.history()
    assert pins==c["dev"]
    labs=("sample","volume","free_outside","oracle")
    factors={l:1. for l in labs}
    sizes={}
    lanes={}
    for ai,a in enumerate(ARCH):
        obj=t["objects"][a]
        sizes[a]=sum(obj["all_alloc"].values())
        for f,fn in enumerate(FN):
            def fee(s):
                hist=obj["fees"][fn+":"+s]
                assert len(hist)==1
                return int(next(iter(hist)))
            outer,miss,hit=map(fee,("outer","miss","hit"))
            groups=[[] for _ in h.W]
            volume=F(0)
            base=sample=n=success=0
            detail=[]
            for w,(prev,weight) in old[a,fn].items():
                z,r,m=data[f,w]
                new=(r,m)[ai]+(prev if z<2 else 0)
                assert (r,m)[ai]==(outer if z==0 else miss if z==1 else hit)
                if BASE<=w<BASE+M:
                    j=(w-BASE)>>17
                    o,d,y=c["counts"][f]["population"][j]
                    assert o+d+y==1<<17
                    vol=F((outer+prev)*o+(miss+prev)*d+hit*y,1<<17)
                    detail.append([j,f"{w:08x}",prev,z,new,float(vol)])
                    base+=prev
                    sample+=new
                    volume+=vol
                    n+=1
                    success+=int(z>1)
                    free=float(vol)
                else:
                    assert z==0
                    vol=new
                    free=prev
                for g,wt in enumerate(weight):
                    groups[g].append([v*wt for v in (prev,new,float(vol),free,min(prev,new))])
            assert n==64 and sorted(q[0] for q in detail)==list(range(64))
            sums=[[math.fsum(x) for x in zip(*lst)] for lst in groups]
            for j,lab in enumerate(labs,1):
                factors[lab]*=math.prod((x[j]/x[0])**(p/6) for x,p in zip(sums,h.W))
            active=M-c["counts"][f]["total"][0]
            diff=(volume-base)*M/(n*active)
            lanes[a+"/"+fn]={"fee":[outer,miss,hit],"n":n,"sample_hits":success,
                             "sum":[base,sample,float(volume)],"mean":[base/n,sample/n,float(volume/n)],
                             "volume_change":float(volume/base-1),"break_even_uniform_front_cut":float(diff),
                             "strata":sorted(detail),"groups":sums}
            print(a,fn,base,sample,float(volume),float(volume/base-1),float(diff))
    size=math.prod(1+sizes[a]/(65536+h.OLD[a]) for a in ARCH)**.25
    totals={k:r*(size if k in ("sample","volume") else 1) for k,r in factors.items()}
    print("allocated",sizes,"factors",factors,"proxy",totals)
    return {"start":start,"finish":stamp(),"driver":sha("price.py"),"target":sha("target.json"),
            "source":pins,"old_bytes":h.OLD,"alloc":sizes,"lanes":lanes,
            "columns":"fee: outer miss hit; sum/mean: old sample volume; strata: j word old probe sample volume; groups: old sample volume free_outside oracle",
            "instruction":factors,"size":size,"package_proxy":totals,
            "scope":"Declines and outside pay whole same-word #50 with no extra glue. Volume uses measured populations per 131072-word stratum with #50 and group weights fixed there. Free outside also waives bytes; oracle chooses cheaper observed word for free. Unmeasured factors unchanged."}


if __name__=="__main__":
    save("price.json",run())
