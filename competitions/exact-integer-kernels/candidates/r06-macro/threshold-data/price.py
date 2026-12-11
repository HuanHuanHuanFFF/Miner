"""Optimistic group prices from the two permitted development members only."""
from collections import defaultdict
import json
import math
from core import FN,HERE,P,R,TS,get_grid,ZS,BASE,sha,dump,unpacked

OLD=(18960,20500)
WEIGHTS=(.55,.30,.05)
U=1<<23


def weights(f,w):
    e=(w>>23)&255
    k=64 if 96<=e<=134 else 4
    j=w%U//(U//k)
    def prob(sd):
        step=2.**(e-127)/(sd*math.sqrt(2))
        return math.erfc((1+j/k)*step)-math.erfc((1+(j+1)/k)*step)
    typ=(.9 if w>>31 else .1)*prob(3) if f=="exp" else .4*prob(3)+.1*prob(1)
    return (typ if e not in (0,255) else 0.,1/(78*k) if k==64 else 0.,1/(512*k))


def load():
    lanes,meta=get_grid()
    machine=json.loads((HERE/"machine.json").read_bytes())
    raw=unpacked("trace.jsonl.gz",machine["trace_sha256"])
    seen={(f,w):(kind,ns) for f,w,_,_,kind,*ns in raw}
    packet=json.loads((HERE/"cap.json").read_bytes())
    grouped=defaultdict(list)
    for f,base,rho,j,ids,cap,_ in unpacked("clusters.jsonl.gz",packet["clusters_sha256"]):
        grouped[f].append((base,ids,cap))
    flexible=defaultdict(list)
    for key,(cap,_,_) in packet["free_address"][1].items():
        fn,w=key.split("/")
        flexible[fn].append((int(w,16),list(range(128)),cap))
    compact={}
    for t,f in lanes:
        records=[]
        for w,old in lanes[t,f]:
            kind,ns=seen[f,w]
            records.append((w,old,weights(f,w),kind,ns[TS.index(t)]))
        for g in range(3):
            assert abs(math.fsum(m[g] for w,c,m,_,_ in records)-1)<1e-10
            ref=meta["targets"][t]["lanes"][f]["per_source"]["50"][g]
            assert abs(math.fsum(m[g]*c for w,c,m,_,_ in records)-ref)<1e-10
        compact[t,f]=records
    return compact,grouped,flexible,machine


def price(records,g,which,mode,clusters):
    # The central uniform-word population in each dev stratum is 2^17.
    base=total=0.
    opportunities={}
    for w,c,m,kind,n in records:
        wgt=m[g]
        base+=c*wgt
        central=122<=((w>>23)&255)<=130
        if not central:
            if mode in ("gift","low20"):
                fee=c
            elif mode=="exact_extremes":
                fee=n+(c+1 if kind=="trial" else 0)
            else:
                # Deliberately grant all noncentral trial returns.
                fee=n
            total+=wgt*fee
            continue
        assert kind=="trial"
        hit={"low20":20,"prefix_only":13}.get(mode,n)
        miss={"gift":0,"low20":0,"prefix_only":13,"early":13,"exact_extremes":n+1,"complete":n+1}[mode]
        if which=="all":
            total+=wgt*hit
        else:
            total+=wgt*(c+miss)
            opportunities[w//(2*R)]=((c+miss-hit)*wgt/(2*R),wgt/(2*R))
    if which=="all":
        return [base,total,1.]
    assert len(opportunities)==9*2*64
    unit=R if which=="any64" else R//P
    savings=mass=0.
    for start,ids,cap in clusters:
        items=[opportunities[(start+i*R)//(2*R)] for i in ids]
        rem=cap
        for a,p in sorted(items,reverse=True):
            k=min(unit,rem)
            rem-=k
            savings+=k*max(0,a)
            if not rem:
                break
        assert not rem
        rem=cap
        for a,p in sorted(items,key=lambda x:-x[1]):
            k=min(unit,rem)
            rem-=k
            mass+=k*p
            if not rem:
                break
    return [base,total-savings,mass]


def main():
    data,fixed,flexible,machine=load()
    sz=[machine["targets"][t]["sum"] for t in TS]
    sizes={"front":sz,"whole8k":[8192]*2,"add": [n+b for n,b in zip(OLD,sz)]}
    cases={}
    for key,clusters in (("all",None),("fixed",fixed),("any64",flexible)):
        modes=("complete",) if key=="all" else ("complete","early","prefix_only","exact_extremes","gift","low20")
        for mode in modes:
            means={}; value=0.
            for (t,f),records in data.items():
                group=[price(records,g,key,mode,clusters[f] if clusters else []) for g in range(3)]
                means[t+"/"+f]=group
                value+=sum(WEIGHTS[i]*math.log(b/a) for i,(a,b,m) in enumerate(group))/6
            ratios={kind:math.exp(value)*math.prod(((65536+b)/(65536+a))**.25 for a,b in zip(OLD,size))
                    for kind,size in sizes.items()}
            cases[key+"/"+mode]={"means":means,"ratios":ratios}
            print(key,mode,*(round(x,6) for x in ratios.values()))
    dump("price.json",{"scope":"Development only; historical Hard and tail multipliers cancel.",
       "zip":ZS,"baseline":BASE,"old_bytes":OLD,"cases":cases,"sizes":sizes,
       "cap_sha256":sha((HERE/"cap.json").read_bytes()),"trace_sha256":machine["trace_sha256"],
       "groups":["Typical","Wide","Uniform"],"group_columns":["old","conditional_price","central_hit_mass_cap_except_all"]})


if __name__=="__main__":
    main()
