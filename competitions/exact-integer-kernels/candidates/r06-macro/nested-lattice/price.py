"""All six time terms; optimistic floor if each target could execute the RV arithmetic."""
from collections import Counter
from math import fsum,prod
import gzip
import json
from synth import HERE,LO,M,S,FN,ARCH,sha,digest,save,helper
from host import L


def run():
    host,t=[json.loads((HERE/(n+".json")).read_bytes()) for n in ("host","target")]
    assert sha("target.py")==t["driver"] and sha("host.json")==t["host"]
    assert all(sha(n)==z for q in t["targets"].values() for n,z in q["files"].items())
    raw=gzip.decompress((HERE/"trace.jsonl.gz").read_bytes())
    assert digest(raw)==t["plain"] and sha("trace.jsonl.gz")==t["trace"]
    grid={(r[0],r[1]):r for r in map(json.loads,raw.splitlines()) if r[2]}
    assert len(grid)==20184
    hh=helper().prior().base()
    dev,meta=hh.helper("fused-coordinate/test.py").dev()
    m=hh.helper("central-budget/screen.py")
    lanes={}
    sizes=[]
    for aidx,a in enumerate(ARCH):
        prices=t["targets"][a]
        sizes.append(prices["alloc"])
        for f,name in enumerate(FN):
            def fee(arch,s,key):
                fees=list(map(int,t["targets"][arch]["paths"][f"{name}/{s}/{key}"]))
                assert len(fees)==1
                return fees[0]
            old=dev[a,f]
            strata=m.strata([(w,n) for w,(_,n) in old.items()])
            mu=m.measure(strata,name,lambda f,s:None)
            parts={k:[] for k in ("base","dev","lo","hi","inside","all_hit","both_RV","gift_body")}
            stat=[Counter(),Counter()]
            nseen=0
            for i,(w,(y,n)) in enumerate(old.items()):
                r=grid[f,w]
                s=w>>31
                rate=r[5+aidx]
                path=("out","guard","hit")[min(r[4],2)]
                assert y==r[3] and rate==fee(a,s,path)
                weight=mu[i]
                prev=weight*n
                paid=rate+n*int(r[4]<2)
                parts["base"].append(prev)
                parts["dev"].append(weight*paid)
                j=(w%S-LO)//L
                if not 0<=j<256:
                    assert path=="out"
                    for label in ("lo","hi"):
                        parts[label].append(weight*paid)
                    for label in ("inside","all_hit","both_RV","gift_body"):
                        parts[label].append(prev)
                    continue
                row=host["layers"][j]
                assert row["w"]==((w%S)&-L)
                out,no,yes=row["price"][2*f+s]
                assert out==0 and no+yes==L
                nseen+=1
                good=fee(a,s,"hit")
                extra=n+fee(a,s,"guard")-good
                assert extra>0
                l,u=strata[i][4]
                width=(u-l)*no/L
                for key,x,z in (("lo",u-width,u),("hi",l,l+width)):
                    v=weight*(good+extra*no/L)
                    v[0]=weight[0]*good+extra*m.density(name,s,x,z)
                    parts[key].append(v)
                    if key=="lo":
                        parts["inside"].append(v)
                rv=fee(ARCH[0],s,"hit")
                parts["all_hit"].append(weight*good)
                parts["both_RV"].append(weight*rv)
                parts["gift_body"].append(weight*(rv-10))
                stat[s].update(base=n,dev=paid,grid_hits=int(r[4]>1),faster=int(paid<n),hits=yes,
                               volume=good*L+extra*no)
            assert nseen==512
            avg={k:[fsum(v) for v in zip(*rows)] for k,rows in parts.items()}
            assert max(abs(x-y) for x,y in zip(avg["base"],meta["targets"][a]["lanes"][name]["per_source"]["50"]))<4e-11
            lanes[a+"/"+name]={"per_sign":stat,"means":avg,
                               "local":[[r["base"]/256,r["dev"]/256,r["volume"]/(4*M)] for r in stat]}
    oldbytes=(18960,20500)
    summary={}
    for k in parts:
        ratio=prod((v["means"][k][j]/v["means"]["base"][j])**(w/6)
                   for v in lanes.values() for j,w in enumerate((.55,.30,.05)))
        size=oldbytes
        if k in ("dev","lo","hi"):
            size=[b+c for b,c in zip(oldbytes,sizes)]
        if k in ("all_hit","both_RV","gift_body"):
            size=[8192,8192]
        total=ratio*prod((65536+b)/(65536+c) for b,c in zip(size,oldbytes))**.25
        summary[k]={"instruction":ratio,"charged":size,"package":total}
    return {"driver":sha("price.py"),"target":sha("target.json"),"dev":meta["raw_sha256"],
            "scope":"dev exact paired. lo/hi real counts and Typical extrema. inside lo without outer and bytes. all_hit charged total 8KiB and no outer, both_RV both pay RV fees, gift_body further refunds ten. Hard and tail held.",
            "summary":summary,"lanes":lanes}


if __name__=="__main__":
    d=run()
    save("price.json",d)
    print({k:round(v["package"],7) for k,v in d["summary"].items()})
    for k,v in d["lanes"].items():
        print(k,v["local"])
