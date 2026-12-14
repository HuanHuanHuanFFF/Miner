"""10% whole-pack triage on the *public engineering grid*, no scoring file.

No hard input corpus. Other functions, Hard, code size and tail multiplier
constant. The replacement dispatcher is free, with the faster of old or
constant budget for each word. An optimistic comparison on this grid only.
"""
import gzip
import hashlib
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
GRID=HERE.parents[1]/"measurement/run-48755072668/eik-r03-90m-48755072668/r05-public-portfolio.jsonl.gz"
FRAC=1<<23
ARCH=("rv32im","thumbv6m")
W=(.55,.30,.05)


def weight(w):
    e=(w>>23)&255
    n=64 if 96<=e<=134 else 4
    if 1<=e<=254:
        k=(w&(FRAC-1))//(FRAC//n)
        a=math.ldexp(1.0,e-127)/math.sqrt(2)
        t=0.0
        for q,s in ((.8,3),(.2,1)):
            t+=q*.5*(math.erfc((a/s)*(1+k/n))-math.erfc((a/s)*(1+(k+1)/n)))
    else:
        t=0.
    return (t,1/(78*n) if 96<=e<=134 else 0,1/(512*n))


def domain(w,scope):
    sign=w>>31
    m=w&0x7fffffff
    return {
        "Q2_low":0x3e800000<=m<0x40000000,
        "Q2_and_ep":0x3e800000<=m<(0x405b0000 if sign else 0x41580000),
        "all_central_table_banks":0x3e800000<=m<(0x40de0000 if sign else 0x41580000),
        "wider_than_projected_banks":0x3e000000<=m<0x41800000,
        "all_input_words":True,
    }[scope]


def main():
    data={a:[] for a in ARCH}
    raw=GRID.read_bytes()
    receipt=json.loads(GRID.with_suffix("").with_suffix(".json").read_bytes())
    digest=hashlib.sha256(raw).hexdigest()
    assert digest==receipt["raw_sha256"]
    for line in gzip.decompress(raw).splitlines():
        arch,fn,w,out,cost=json.loads(line)
        if fn=="sigmoid":
            x=int(w,16)
            data[arch].append((x,int(cost["50"]),weight(x)))
    assert all(len(d)==6728 for d in data.values())
    mean={a:[sum(c*p[j] for _,c,p in d) for j in range(3)] for a,d in data.items()}
    for a,m in mean.items():
        assert all(abs(x-y)<1e-10 for x,y in zip(m,receipt["targets"][a]["lanes"]["sigmoid"]["per_source"]["50"]))
    out={"meaning":__doc__,"source_grid_sha256":digest,"group_order":["Typical","Wide","Uniform"],
         "baseline_means":mean,"pack_sensitivity":1/6,"scopes":{}}
    for name in ("Q2_low","Q2_and_ep","all_central_table_banks","wider_than_projected_banks","all_input_words"):
        selected={a:[(w,c,p,domain(w,name)) for w,c,p in d] for a,d in data.items()}
        mass=[sum(p[j] for _,_,p,h in selected["thumbv6m"] if h) for j in range(3)]
        contribution={a:[sum(c*p[j] for _,c,p,h in d if h) for j in range(3)]
                      for a,d in selected.items()}

        def ratio(cost,aa):
            s=0.
            for a in aa:
                new=[sum((min(c,cost) if h else c)*p[j] for _,c,p,h in selected[a]) for j in range(3)]
                s+=sum(b*math.log(n/m) for b,n,m in zip(W,new,mean[a]))
            return math.exp(s/6)

        def lastcost(aa):
            if ratio(1,aa)>.9:
                return None
            lo,hi=1.,200.
            for _ in range(32):
                mid=(lo+hi)/2
                if ratio(mid,aa)<=.9:
                    lo=mid
                else:
                    hi=mid
            return lo

        out["scopes"][name]={"grid_mass":mass,"baseline_weighted_cost_from_matching_words":contribution,
             "M0_only_ratios_for_replacement_cost":{str(k):ratio(k,("thumbv6m",)) for k in (1,4,8,12,16,20,24,32)},
             "both_targets_ratios_for_replacement_cost":{str(k):ratio(k,ARCH) for k in (1,4,8,12,16,20,24,32)},
             "threshold_instructions_for_10_percent_M0_only":lastcost(("thumbv6m",)),
             "threshold_instructions_for_10_percent_both_targets":lastcost(ARCH)}
    (HERE/"envelope-receipt.json").write_text(json.dumps(out,indent=2)+"\n",encoding="ascii")
    print(json.dumps(out,indent=2))


if __name__=="__main__":
    main()
