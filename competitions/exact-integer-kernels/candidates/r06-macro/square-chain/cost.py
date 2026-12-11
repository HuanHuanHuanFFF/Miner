"""Price the complete raw exp attempt, including every decline and outside call."""

import gzip
import json
import math

import numpy as np

from check import ARC_SHA, REF, load, native_domain, old_data
from design import HERE, save, sha


def main():
    check=(HERE/"check.json").read_bytes()
    t=json.loads(check)["target"]
    bs=(HERE/"target.jsonl.gz").read_bytes()
    assert sha(bs)==t["gzip_sha256"]
    raw=gzip.decompress(bs)
    assert sha(raw)==t["raw_sha256"]
    lookup={}
    for line in raw.splitlines():
        a,w,y,n,r,o=json.loads(line)
        lookup[a,int(w,16)]=(int(y,16),n,r,o)

    # The unmodified strata code specifies only the public distributions.
    path=HERE.parent/"central-budget/screen.py"
    digest=sha(path.read_bytes())
    central=load("sq3_public_strata",path,digest)
    old,meta,fixed=old_data()
    oldmeans,changed,free,leaf={}, {}, {}, {}
    decisions={}
    domain=(2**-5,8.)
    for (a,f), data in old.items():
        inputs=[(w,n) for w,(_y,n) in data.items()]
        strata=central.strata(inputs)
        weights=central.measure(strata,f,lambda f,s: None)
        ns=np.array([n for w,n in inputs])
        p=(a,f)
        oldmeans[p]=ns@weights
        assert np.allclose(oldmeans[p],meta["targets"][a]["lanes"][f]["per_source"]["50"],
                           rtol=0,atol=2e-11)
        changed[p]=free[p]=leaf[p]=oldmeans[p]
        if f!="exp":
            continue
        dm=central.measure(strata,f,lambda f,s:domain)
        hot=(dm[:,1]!=0)
        assert hot.tolist()==[native_domain(w) for w,_ in inputs]
        hit,probe,toold,opt,gift=[],[],[],[],[]
        for (w,k),inside in zip(inputs,hot,strict=True):
            y,n,r,cost=lookup[a,w]
            assert cost==k
            if y:
                assert inside and y==data[w][0]
            hit.append(bool(y))
            probe.append(n)
            toold.append(n if y else n+k)
            opt.append(min(n,k) if y else k)
            # Free reduction, packing, guard and all missing words returned
            # correctly; only standalone reduced-to-value ABI is charged.
            gift.append(r if inside else k)
        changed[p]=np.array(toold)@weights
        free[p]=np.array(opt)@weights
        leaf[p]=np.array(gift)@weights
        decisions[a]={
            "domain_mass":dm.sum(axis=0).tolist(),
            "certified_during_probe_mass":(np.array(hit)@weights).tolist(),
            "raw_probe_only_group_mean_ignores_fallback":(np.array(probe)@weights).tolist(),
            "raw_plus_old_fallback_group_mean":changed[p].tolist(),
            "old_exp_group_mean":oldmeans[p].tolist(),
        }

    def score(d,sizes):
        logs=[]
        for (a,f), triple in d.items():
            assert min(triple)>=1
            h=fixed["targets"][a]["functions"][f]["hard"]
            tp=math.log1p(max(0.,h["p999"]-20*triple[0])/1e6)
            logs.append(float(np.log(triple)@central.WEIGHTS)+.10*(math.log(h["mean"])+tp))
        return math.exp(sum(logs)/6)*math.prod((1+v/65536)**.25 for v in sizes.values())

    sizes0=fixed["bytes"]
    assert set(central.TARGETS)<=sizes0.keys()
    bs0={k:sizes0[k] for k in central.TARGETS}
    assumed={k:8192 for k in bs0}
    base=score(oldmeans,bs0)
    ratios={
        "charged_probe_attempt_plus_old_on_all_declines_8KiB_assumed":score(changed,assumed)/base,
        "free_per_word_choose_faster_with_no_decline_cost_8KiB_assumed":score(free,assumed)/base,
        "gift_raw_reduction_and_rounding_leaving_measured_value_leaf_8KiB_assumed":score(leaf,assumed)/base,
    }
    report={
        "scope":"Conditional engineering proxy only. Entire replacement hypothetically 8 KiB each; "
                "Hard summary and other two functions unchanged. No target old fallback execution in probe.",
        "baseline_projected":base,"archive_sha256":ARC_SHA,"public_50_source_sha256":REF,
        "cost_driver_sha256":sha(__import__("pathlib").Path(__file__).read_bytes()),
        "central_helper_sha256":digest,"target_check_sha256":sha(check),
        "group_order":["Typical","Wide","Uniform"],"exp":decisions,"ratios":ratios,
    }
    save("cost.json",report)
    print(ratios)


if __name__=="__main__":
    main()
