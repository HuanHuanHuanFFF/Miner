"""Integrate empirical path fees and per-block acceptance counts, including handoffs."""
from collections import Counter
import gzip
import json
from math import fsum,prod

from synth import HERE,LO,M,S,ARCH,parent,sha,digest,save


def run():
    p=parent()
    m=p.helper("central-budget/screen.py")
    dev,src=p.helper("fused-coordinate/test.py").dev()
    host,t=[json.loads((HERE/(n+".json")).read_bytes()) for n in ("host","target")]
    assert t["host"]==sha("host.json") and t["driver"]==sha("machine.py")
    assert all(sha(n)==v for obj in t["objects"].values() for n,v in obj["files"].items())
    raw=gzip.decompress((HERE/"trace.jsonl.gz").read_bytes())
    assert sha("trace.jsonl.gz")==t["trace"] and digest(raw)==t["plain"]
    grid={r[0]:r for r in map(json.loads,raw.splitlines()) if r[1]}
    assert len(grid)==6728 and len(host["groups"])==640
    prior=HERE.parent/"embedded-step/full.json"
    assert sha(prior)=="331c280281797607aea6adf83af589c948caede7701518c85a2a7e4d2320f533"
    prior_groups=json.loads(prior.read_bytes())["groups"]
    assert all(x[0]==y[0] and x[-1]==y[-1] for x,y in zip(prior_groups,host["groups"][320:448],strict=True))
    oldsize=(18960,20500)
    cost={}
    for j,a in enumerate(ARCH):
        obj=t["objects"]["complete-"+a]
        def path(g):
            ns=list(map(int,obj["paths"][g]))
            assert len(ns)==1
            return ns[0]
        lane=dev[a,0]
        strata=m.strata([(w,n) for w,(y,n) in lane.items()])
        mu=m.measure(strata,"exp",lambda f,s:None)
        bands=[Counter() for _ in range(10)]
        acc={name:[] for name in ("base","same","lo","hi","domain","free_full","phase_only","free_pick")}
        used=set()
        for i,(w,(y,n)) in enumerate(lane.items()):
            r=grid[w]
            assert y==r[2] and r[3] in (0,y)
            success=bool(r[3])
            phase,probe=r[4+2*j:6+2*j]
            old=mu[i]*n
            sampled=mu[i]*(probe+(0 if success else n))
            acc["base"].append(old)
            acc["same"].append(sampled)
            acc["free_pick"].append(mu[i]*(min(n,probe) if success else n))
            if not LO<=w%S<LO+5*M:
                assert not success and probe==path("out")
                for key in ("lo","hi"):
                    acc[key].append(sampled)
                for key in ("domain","free_full","phase_only"):
                    acc[key].append(old)
                continue
            sign=w//S
            index=320*sign+((w%S-LO)>>17)
            start,no,yes,_,_=host["groups"][index]
            assert int(start,16)==w&~131071 and no+yes==131072 and index not in used
            used.add(index)
            h,d=path("hit"+str(sign)),path("reject"+str(sign))
            assert probe==(h if success else d)
            penalty=d+n-h
            assert penalty>0
            l,u=strata[i][4]
            width=(u-l)*no/131072
            ml=m.density("exp",sign,u-width,u)
            mh=m.density("exp",sign,l,l+width)
            assert ml<=mh+1e-16
            for key,v in (("lo",ml),("hi",mh)):
                cell=mu[i]*(h+penalty*no/131072)
                cell[0]=mu[i,0]*h+v*penalty
                acc[key].append(cell)
                if key=="lo":
                    acc["domain"].append(cell)
            acc["free_full"].append(mu[i]*h)
            acc["phase_only"].append(mu[i]*phase)
            bands[index>>6].update(old=n,same=probe+(0 if success else n),
                                    faster=int(success and n>probe),grid_hits=int(success),hits=yes,
                                    uniform_new=h*131072+penalty*no)
        assert len(used)==640
        means={key:[fsum(k) for k in zip(*rows)] for key,rows in acc.items()}
        assert max(abs(x-y) for x,y in zip(means["base"],src["targets"][a]["lanes"]["exp"]["per_source"]["50"]))<4e-11
        cost[a]={"alloc":sum(obj["alloc"].values()),"bands":bands,"means":means}
    summary={}
    for key in means:
        instr=prod((v["means"][key][j]/v["means"]["base"][j])**(p/6)
                   for v in cost.values() for j,p in enumerate((.55,.30,.05)))
        size=[b+cost[a]["alloc"] for a,b in zip(ARCH,oldsize)] if key in ("same","lo","hi") else (
            [8192,8192] if key in ("free_full","phase_only") else oldsize)
        ratio=instr*prod((65536+b)/(65536+c) for b,c in zip(size,oldsize))**.25
        summary[key]={"instructions":instr,"size":size,"proxy":ratio}
    return {"driver":sha("price.py"),"target":sha("target.json"),"source":src["raw_sha256"],
            "prior":sha(prior),"matched_groups":len(prior_groups),
            "model":"exp only, T/W/U; old same-stratum price with handoff transfer free. same: grid, lo/hi: volume and endpoint placement. domain: lo, no outer or added bytes. free_full/phase_only: full package 8KiB, no outer cost, all hit.",
            "cost":cost,"summary":summary}


if __name__=="__main__":
    d=run()
    save("price.json",d)
    print({k:round(r["proxy"],8) for k,r in d["summary"].items()})
    for a,r in d["cost"].items():
        print(a,[(v["old"]/64,round(v["uniform_new"]/M,4),v["faster"]) for v in r["bands"]])
