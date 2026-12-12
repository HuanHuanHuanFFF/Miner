"""Full region, real seven-binade frequency, independent overlap controls."""
from collections import Counter
import gzip
import json
from math import fsum,prod
from synth import HERE,LO,M,ARCH,sha,digest,save,module

N=131072


def report():
    prior={"embedded-step/price.json":"60c8edf7cefde74ec7362bb63dbdf7d7c8530a45d9a4ec264b65efa2e4d48ef0",
           "telescoping-axis/price.json":"9cf7a66c23c0c8ec7460545f47859ae8c17133494da9f12889ce23dadcc99691"}
    assert all(sha(HERE.parent/n)==v for n,v in prior.items())
    old0,old1=[json.loads((HERE.parent/n).read_bytes()) for n in prior]
    h,t=[json.loads((HERE/(n+".json")).read_bytes()) for n in ("host","target")]
    assert h["driver"]==t["driver"]==sha("test_axis.py") and t["host"]==sha("host.json")
    assert sha("core.c")==h["core"] and sha("design.json")==h["design"]
    assert all(sha(n)==v for r in t["objects"].values() for n,v in r["files"].items())
    raw=gzip.decompress((HERE/"trace.jsonl.gz").read_bytes())
    assert digest(raw)==t["plain"] and sha("trace.jsonl.gz")==t["trace"]
    p=module("embedded-step/synth.py").parent()
    m=p.helper("central-budget/screen.py")
    dev,meta=p.helper("fused-coordinate/test.py").dev()
    grid={r[0]:r for r in map(json.loads,raw.splitlines()) if r[1]}
    assert len(grid)==6728 and len(h["groups"])==448
    records={}
    size=1.
    for j,a in enumerate(ARCH):
        lane=dev[a,0]
        strata=m.strata([(w,n) for w,(y,n) in lane.items()])
        weights=m.measure(strata,"exp",lambda f,s:None)
        obj=t["objects"][a]
        size*=(1+obj["alloc"]/(65536+(18960,20500)[j]))**.25
        def fee(key):
            n=list(map(int,obj["paths"][key]))
            assert len(n)==1
            return n[0]
        hit,rej,out=map(fee,("hit","reject","out"))
        groups={k:[] for k in ("base","sample","lo","hi","inside","ideal")}
        bands=[Counter() for _ in range(7)]
        used=set()
        for i,(w,(r,n)) in enumerate(lane.items()):
            wt=weights[i]
            y,ok,c=grid[w][2],grid[w][3],grid[w][4+j]
            assert y==r and ok in (0,y)
            paid=c+(0 if ok else n)
            groups["base"].append(wt*n)
            groups["sample"].append(wt*paid)
            if not LO<=w<LO+7*M:
                assert c==out and not ok
                for k in ("lo","hi"):
                    groups[k].append(wt*paid)
                for k in ("inside","ideal"):
                    groups[k].append(wt*n)
                continue
            ix=(w-LO)//N
            start,no,yes,_=h["groups"][ix]
            assert start==w&-N and yes+no==N and c==(hit if ok else rej)
            assert ix not in used
            used.add(ix)
            penalty=rej+n-hit
            assert penalty>0
            l,u=strata[i][4]
            gap=(u-l)*no/N
            for k,low,high in (("lo",u-gap,u),("hi",l,l+gap)):
                z=wt*(hit+penalty*no/N)
                z[0]=wt[0]*hit+penalty*m.density("exp",1,low,high)
                groups[k].append(z)
                if k=="lo":
                    groups["inside"].append(z)
            groups["ideal"].append(wt*hit)
            bands[ix//64].update(old=n,grid=paid,grid_hits=int(bool(ok)),hits=yes,
                                 faster=int(paid<n),counted=hit*N+penalty*no)
        assert len(used)==448
        data=[]
        for i,r in enumerate(bands):
            control=None
            if i<4:
                u=old1["prices"][a]["bands"][i]
                assert u["old"]==r["old"]
                control=u["low_counted"]/M
            if i>=5:
                ref,control=old0["cases"]["axis"]["per_target"][a]["bands"][i-5]["uniform_costs"]
                assert ref==r["old"]/64
            assert r["hits"]==h["hits"][i]
            data.append([i-5,r["old"]/64,r["grid"]/64,r["counted"]/M,control])
        avg={k:[fsum(v) for v in zip(*vs)] for k,vs in groups.items()}
        assert max(abs(x-y) for x,y in zip(avg["base"],meta["targets"][a]["lanes"]["exp"]["per_source"]["50"]))<4e-11
        records[a]={"fees":[hit,rej,out],"bytes":obj["alloc"],"bands":bands,"comparison":data,"means":avg}
    ratio={k:prod((b["means"][k][i]/b["means"]["base"][i])**(x/6)
                  for b in records.values() for i,x in enumerate((.55,.30,.05))) for k in groups}
    return {"driver":sha("price.py"),"target":sha("target.json"),"dev":meta["raw_sha256"],
            "previous":prior,"targets":records,"compare":"e old grid full estimator previous low multiply",
            "model":"T/W/U exp; others held. Same dev calls sample; exact counts, old fee fixed per stratum, endpoint placement lo/hi. Declines to marker plus full old invoke, extra jump free. inside/ideal waive new bytes and outer, ideal waives declines.",
            "instruction":ratio,"size":size,"package":{k:r*(size if k in ("sample","lo","hi") else 1) for k,r in ratio.items()}}


if __name__=="__main__":
    v=report()
    save("price.json",v)
    print(v["package"])
    for a,r in v["targets"].items():
        print(a,r["comparison"])
