"""Independent stratum-weighted front + actual rejections vs public development."""
import gzip
import json
import math
from tester import MODES,trial,SHARED
from fit import HERE,START,base,sha,dump

OLD=(18960,20500)
R=131072
SIZES=(.55,.30,.05)
SEAMS=(49,138,226,315)


def weights(w):
    e=w>>23&255
    n=64 if 96<=e<=134 else 4
    j=(w&8388607)//(8388608//n)
    c=math.ldexp(1.,e-127)/(3*math.sqrt(2))
    typ=0. if e in (0,255) else (.9 if w>>31 else .1)*(math.erfc((1+j/n)*c)-math.erfc((1+(j+1)/n)*c))
    return typ,1/(78*n) if n==64 else 0.,1/(512*n)


def main():
    g,meta=SHARED.dev()
    host=json.loads((HERE/"host.json").read_bytes())
    targets=json.loads((HERE/"target.json").read_bytes())
    raw=(HERE/"trace.jsonl.gz").read_bytes()
    assert sha(raw)==targets["trace"]
    calls={r[0]:r for r in map(json.loads,gzip.decompress(raw).splitlines()) if r[1]}
    assert len(calls)==6728
    results={}
    for k,m in enumerate(MODES):
        detail={}
        packages={p:[] for p in ("overlay","axis_only_same_size","axis_only_plus_bytes","only_refine_increment")}
        for idx,a in enumerate(trial.ARCH):
            obj=targets["objects"][m+"-"+a]
            oldbytes=OLD[idx]
            baseobj=targets["objects"]["plain-"+a]
            def count(path):
                hist=obj["paths"][path]
                assert len(hist)==1
                return int(next(iter(hist)))
            fees=[]
            for j,(hot,lift,left) in enumerate(host["strata_hot_rescue_decline"][m]):
                e=j//64
                seam=sum(base(i+1)-base(i) for i in SEAMS if (base(i)-START)//R==j)
                assert seam<=left
                pref=sum(n*count(name+str(e)) for name,n in zip(("hot","rescue","miss","seam"),
                         (hot,lift,left-seam,seam)) if n)/R
                fees.append((pref,left/R))
            rows=[]
            for w,(_,baseline) in g[a,0].items():
                entry=calls[w]
                j=(w-START)//R
                actual=entry[7+4*idx+k]+(baseline+1 if not entry[3+k] else 0)
                if 0<=j<128:
                    pref,miss=fees[j]
                    pop=pref+miss*(1+baseline)
                    direct=pop
                else:
                    pop=actual
                    direct=baseline
                rows.append([weights(w),j,baseline,actual,pop,direct])
            def mean(group,field,q):
                return math.fsum(p[field]*p[0][q] for p in group)/math.fsum(p[0][q] for p in group)
            byband={}
            for e in (0,1):
                sub=[r for r in rows if r[1]//64==e]
                assert len(sub)==64
                byband[str(e)]={"equal":[mean(sub,f,1) for f in (2,3,4)],
                    "normal":[mean(sub,f,0) for f in (2,3,4)],
                    "measured_declines":sum(not calls[w][3+k] for w in calls if (w-START)>>23==e)}
            means=[[mean(rows,f,q) for q in range(3)] for f in (2,3,4,5)]
            assert max(abs(p-q) for p,q in zip(means[0],meta["targets"][a]["lanes"]["exp"]["per_source"]["50"]))<1e-9
            detail[a]={"bands":byband,"means":means}
            for name in packages:
                size=0 if name=="axis_only_same_size" else obj["alloc"]
                x=means[2] if name=="overlay" else means[3]
                baseline=means[0]
                if name=="only_refine_increment":
                    size-=baseobj["alloc"]
                    baseline=results["plain"]["targets"][a]["means"][3] if k else means[3]
                ln=sum(s*math.log(b/c) for s,b,c in zip(SIZES,x,baseline))/6
                packages[name].append(ln+.25*math.log1p(size/(65536+oldbytes)))
        totals={n:math.exp(sum(v)) for n,v in packages.items()}
        results[m]={"targets":detail,"ratios":totals}
        print(m,{a:[tuple(round(x,4) for x in e["equal"]) for e in d["bands"].values()] for a,d in detail.items()},
              {s:round(v,7) for s,v in totals.items()})
    dump("price.json",{"scope":"Conditional on historical #50 development stratum costs, frozen Hard and tail.",
        "source":meta["source_sha256"]["50"],"grid":meta["raw_sha256"],"host":sha((HERE/"host.json").read_bytes()),
        "target":sha((HERE/"target.json").read_bytes()),"baseline_bytes":OLD,"transfer":1,
        "band_fields":["old","front_and_reentry_on_dev","front_and_reentry_by_true_coverage"],
        "mean_fields":["old","dev_overlay","real_coverage_overlay","real_coverage_axis_only"],"results":results})


if __name__=="__main__":
    main()
