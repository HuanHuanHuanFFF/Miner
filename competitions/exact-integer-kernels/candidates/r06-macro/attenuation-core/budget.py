"""Apply central-budget's fixed comparison machinery to two attenuation lanes."""
from collections import defaultdict
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"central-budget"))
import screen as base


def domain(f,s):
    return (0.,0.) if f=="exp" else (2.**-5,4. if f=="tanh" else 8.)


def data():
    assert hashlib.sha256(base.ZIP.read_bytes()).hexdigest()==base.ZIP_SHA
    old=defaultdict(list)
    with ZipFile(base.ZIP) as z:
        g=z.read("r05-public-portfolio.jsonl.gz")
        meta=json.loads(z.read("r05-public-portfolio.json"))
        c=json.loads(z.read("compare.json"))
        r=c["champions"][base.REF]
    assert meta["source_sha256"]["50"]==base.REF
    assert hashlib.sha256(g).hexdigest()==meta["raw_sha256"]
    for b in gzip.decompress(g).splitlines():
        t,f,w,_,m=json.loads(b)
        old[t,f].append((int(w,16),m["50"]))
    ix=list(old)
    assert set(ix)==set((t,f) for t in base.TARGETS for f in base.FUNCTIONS)
    grid={p:base.strata(old[p]) for p in ix}
    ins={p:np.asarray([i for _,i in old[p]],dtype=float) for p in ix}
    full={p:base.measure(grid[p],p[1],lambda f,s:None) for p in ix}
    accepted={p:base.measure(grid[p],p[1],domain) for p in ix}
    means={p:ins[p]@full[p] for p in ix}
    for t,f in ix:
        want=meta["targets"][t]["lanes"][f]["per_source"]["50"]
        assert np.max(np.abs(means[t,f]-want))<2e-11
    hard={p:r["targets"][p[0]]["functions"][p[1]]["hard"] for p in ix}
    size={t:r["bytes"][t] for t in base.TARGETS}
    return old,ins,full,accepted,means,hard,size


def score(means,hard,size):
    total=0.
    for p,x in means.items():
        tail=.1*math.log1p(max(0.,hard[p]["p999"]-20*x[0])/1e6)
        total+=float(np.log(x)@base.WEIGHTS)+tail+.1*math.log(hard[p]["mean"])
    return math.exp(total/6)*math.prod((1+n/65536)**.25 for n in size.values())


def main():
    _,ins,_,use,means,hd,size=data()
    auto=score(means,hd,size)
    frozen=json.loads((HERE.parent/"central-budget/result.json").read_bytes())
    assert abs(auto-frozen["baseline_projected"])<1e-10
    mass={p:w.sum(axis=0) for p,w in use.items()}
    def ratio(k,extra,exit,oracle):
        out={}
        for p in ins:
            if p[1]=="exp":
                out[p]=means[p]
                continue
            kdiff=k-ins[p]
            if oracle:
                kdiff=np.minimum(0.,kdiff)
            out[p]=np.maximum(1.,means[p]+kdiff@use[p] + exit*(1.-mass[p]))
        return score(out,hd,{t:s+extra for t,s in size.items()})/auto
    variants={}
    for extra,ext,name,is_oracle in ((0,0,"free_select",True),(8192,2,"8KiB_2exit",False),
                                    (0,0,"no_bytes_or_exit_all_hit",False)):
        lo,hi=1.,256.
        if ratio(lo,extra,ext,is_oracle)>.9:
            m=None
        else:
            for _ in range(40):
                x=(lo+hi)/2
                if ratio(x,extra,ext,is_oracle)<=.9: lo=x
                else: hi=x
            m=lo
        variants[name]={"max_cost_for_10pct":m,"ratio_1":ratio(1,extra,ext,is_oracle),
                        "ratio_20":ratio(20,extra,ext,is_oracle),
                        "ratio_24":ratio(24,extra,ext,is_oracle)}
    d={"scope":"central-budget model restricted to the two attenuation lanes, exp unchanged",
       "source":base.REF,"zip_sha256":base.ZIP_SHA,"baseline":auto,"typ_wide_uniform_mass":
       {f:mass[base.TARGETS[0],f].tolist() for f in base.FUNCTIONS},"all_hit_budgets":variants}
    text=json.dumps(d,indent=2)+"\n"
    (HERE/"budget.json").write_text(text,encoding="ascii")
    print(text,end="")


if __name__=="__main__":
    main()
