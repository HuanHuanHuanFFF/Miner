"""Only the published means constrain Hard. Compute a conditional mixture envelope."""
from collections import Counter,defaultdict
import gzip
import json
import math
from labels import HERE,T,F,N,REF,dump,history,sha

ARCHIVE=HERE.parent/"wide-register/envelope.json"
G=("typical","wide","uniform")
W=(.55,.30,.05)
# Diagnostic set of outer exits by signed #50 source line, not a gate label.
COLD={
    "rv32im/exp":[797,1051,1155,1157,1169,1205,1219],
    "rv32im/sigmoid":[1513,1599,1704,1706,1834,1873],
    "rv32im/tanh":[1284,1303,1389,1422,1435,1438],
    "thumbv6m/exp":[3101,3109,3145,3181],
    "thumbv6m/sigmoid":[4190,4296,4429,4472,4615,4619,4668,4676,4681,4758,4765,4771,4778,4785,4789,4800],
    "thumbv6m/tanh":[3638,3669,3678,3770,3788,3790,3856]
}


def weights(w,f):
    e=(w>>23)&255
    n=64 if 96<=e<=134 else 4
    i=(w&8388607)//(8388608//n)
    def p(sd):
        unit=2.**(e-127)/sd/math.sqrt(2)
        return math.erfc((1+i/n)*unit)-math.erfc((1+(i+1)/n)*unit)
    t=(.9 if w>>31 else .1)*p(3) if f=="exp" else .4*p(3)+.1*p(1)
    return (t if 0<e<255 else 0.,1/(78*n) if n==64 else 0.,1/(512*n))


def development():
    trace=(HERE/"exits.jsonl.gz").read_bytes()
    assert sha(trace)==json.loads((HERE/"labels.json").read_bytes())["trace_sha256"]
    grid,meta=history()
    lanes=defaultdict(list)
    for t,f,w,c,r,h,_ in map(json.loads,gzip.decompress(trace).splitlines()):
        assert c==grid[t,f][w][1]
        lanes[t+"/"+f].append((w,c,r,h,weights(w,f)))
    details={}
    for key,rs in lanes.items():
        t,f=key.split("/")
        named=set(COLD[key])
        assert len(rs)==6728
        floors=defaultdict(lambda:10**7)
        for w,c,*_ in rs:
            floors[w>>23]=min(floors[w>>23],c)
        assert len(floors)==512
        def mean(fn):
            return [math.fsum(v[g]*fn(w,c,r,h) for w,c,r,h,v in rs) for g in range(3)]
        means=mean(lambda w,c,r,h:c)
        assert max(abs(x-y) for x,y in zip(means,meta["targets"][t]["lanes"][f]["per_source"]["50"]))<1e-10
        md={"old":means,"n_named":sum(r in named for w,c,r,h,v in rs),
            "named_grid_mass":mean(lambda w,c,r,h:int(r in named)),
            "named_natural_mass":mean(lambda w,c,r,h:sum(n for j,n in h if j in named)/N),
            "named_price_zero":mean(lambda w,c,r,h:0 if r in named else c),
            "named_price_hot":mean(lambda w,c,r,h:floors[w>>23] if r in named else c),
            "all_price_hot":mean(lambda w,c,r,h:floors[w>>23]),
            "cost_pairs":sorted({(c,floors[w>>23]) for w,c,r,h,v in rs}),
            "exits":{}}
        for width in ("named","all"):
            dist=defaultdict(lambda:[0.,0.,0.])
            for w,c,r,h,v in rs:
                cost=floors[w>>23] if width=="all" or r in named else c
                slot=dist[c,cost]
                for i,q in enumerate(v):
                    slot[i]+=q
            md[width+"_support"]=[[a,b,*v] for (a,b),v in sorted(dist.items())]
        agg=defaultdict(Counter);population=Counter()
        for w,c,r,h,v in rs:
            agg[r][c]+=1
            population.update(dict(h))
        for r in sorted(set(agg)|set(population)):
            md["exits"][r]=[r in named,population[r],dict(agg[r])]
        details[key]=md
    return details


def floor_at(points,x):
    # Cheapest distribution of (old,new) costs with mean old=x. Exact for
    # the real-weight relaxation; a finite 300-element mix can only cost more.
    points=sorted(points)
    if not points[0][0]<=x<=points[-1][0]:
        return None
    def candidates():
        for a,b in points:
            if a==x:
                yield b,((a,b),(a,b),0)
            if a<x:
                for c,d in points:
                    if c>x:
                        u=(x-a)/(c-a)
                        yield b+(d-b)*u,((a,b),(c,d),u)
    y,cert=min(candidates())
    # Check a supporting line against *all* available paths.
    (a,b),(c,d),u=cert
    if a<c:
        assert all((v-b)*(c-a)>=(p-a)*(d-b) for p,v in points)
    return y,cert


def gm(a):
    return math.exp(sum(map(math.log,a))/len(a))


def price(md,base):
    keys=sorted(md)
    def values(g):
        return [base["retired_group_means"][t][f][g] for t,f in (k.split("/") for k in keys)]
    hard=values("hard")
    size=[base["size"][t] for t in T]
    perf=gm(hard)**.1*math.prod(gm(values(g))**w for g,w in zip(G,W))
    size0=math.prod((1+b/65536)**.25 for b in size)
    tail=base["scores"]["overall"]/(perf*size0)
    assert 1-1e-10<=tail<=1.01
    old=gm(hard)
    typical=gm(values("typical"))
    out={"gm_hard":old,"gm_typical":typical,"tail_factor":tail,"size":size}
    for style in ("named_price_zero","named_price_hot","all_price_hot"):
        ratio=math.exp(sum(w*math.log(md[k][style][g]/md[k]["old"][g])/6
                           for k in keys for g,w in enumerate(W)))
        fixed=ratio/tail
        out[style]={"nonhard_factor":ratio,
                    "required_hard_gm_same_bytes":old*(.9/fixed)**10,
                    "ratio_typical_price_hard_same_bytes":fixed*(typical/old)**.1,
                    "equal_total_bytes_if_hard_held":65536*((.9*size0/fixed)**2-1),
                    "equal_total_bytes_if_hard_typical":65536*((.9*size0/fixed)**2*(old/typical)**.2-1)}
    fixed=out["all_price_hot"]["nonhard_factor"]/tail
    mixtures={}
    for stress in (1,1.25,1.5):
        pairs={}
        for k,x in zip(keys,hard):
            # kappa=1 keeps only seen path prices; larger values add
            # synthetic pairs with longer old continuation and same new floor.
            pts=set(tuple(p) for p in md[k]["cost_pairs"])
            pts|={(v+stress*(u-v),v) for u,v in pts}
            pairs[k]=floor_at(pts,x)
        if all(v for v in pairs.values()):
            new=gm([v[0] for v in pairs.values()])
            r=fixed*(new/old)**.1
            mixtures[str(stress)]={"hard_gm_floor":new,"ratio_same_bytes":r,
               "equal_total_bytes_for_10pct":65536*((.9*size0/r)**2-1),
               "ratio_8KiB_total":r*math.sqrt(1+8192/65536)/size0,
               "lower_envelope_and_two_price_cert":pairs}
        else:
            mixtures[str(stress)]={"unsupported":[k for k,v in pairs.items() if not v]}
    out["hard_support"]=mixtures
    # Tightest possible savings with an incremental continuation charge.
    # On each path, keep old automatically if the new completion costs more.
    for width in ("named","all"):
        def charged(tax):
            acc=0.; cert={}
            for k,x in zip(keys,hard):
                points=md[k][width+"_support"]
                choose=lambda old,hot:min(old,hot+tax)
                def avg(i):
                    return math.fsum(choose(u,v)*mix[i] for u,v,*mix in points)
                acc+=sum(w*math.log(avg(i)/md[k]["old"][i]) for i,w in enumerate(W))
                price,proof=floor_at([(u,choose(u,v)) for u,v,*mix in points],x)
                cert[k]=[price,proof]
                acc+=.1*math.log(price/x)
            return math.exp(acc/6)/tail,cert
        low,high=0,1
        while charged(high)[0]<=.9:
            low=high
            high*=2
        while low+1<high:
            mid=(low+high)//2
            if charged(mid)[0]<=.9:
                low=mid
            else:
                high=mid
        out[width+"_optimistic_tax"]={"largest_integer_if_supported":low if charged(0)[0]<=.9 else None,
                 "scenarios":{str(t):charged(t) for t in sorted({0,low,high,8,16,24})}}
    return out


if __name__=="__main__":
    raw=ARCHIVE.read_bytes()
    ref=json.loads(raw)
    assert ref["source_sha256"]==REF
    data=development()
    report={k:price(data,b) for k,b in ref["baseline"].items()}
    dump("envelope.json",{"source":REF,"aggregate_sha256":sha(raw),"group_order":G,"weights":W,
        "line_sets":COLD,"dev":data,"archives":report})
    for k,v in data.items():
        print(k,v["n_named"],[round(x,5) for x in v["named_grid_mass"]],
              [round(x,5) for x in v["named_natural_mass"]],[round(x,3) for x in v["all_price_hot"]])
    for k,r in report.items():
        print(k,r["gm_hard"],r["gm_typical"],r["all_price_hot"])
        print({x:round(y.get("ratio_same_bytes",-1),7) for x,y in r["hard_support"].items()})
