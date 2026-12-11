"""Full-grid proxy, paired history. Hard mean and tail multiplier cancel."""
import gzip
import importlib.util
import json
import sys
from zipfile import ZipFile

import numpy as np
from layout import FN,HERE,build,emit,flat_build,flat_emit,sha
from test import BASE,TS,ZIP,ZS,get_grid

# From entry through the first tag-conditional transfer, inclusive. This
# deliberately includes unrelated work such as the M0+ push in the ablation.
PREFIX = {TS[0]:dict(exp=9,sigmoid=9,tanh=10),TS[1]:dict(exp=8,sigmoid=8,tanh=11)}
PUBLIC = HERE.parent/"central-budget/screen.py"


def load(flat=False):
    prefix="flat-" if flat else ""
    report=json.loads((HERE/(prefix+"result.json")).read_bytes())
    trace=(HERE/(prefix+"trace.jsonl.gz")).read_bytes()
    assert sha(trace)==report["trace_sha256"]
    assert sha((flat_emit(flat_build()) if flat else emit(build()))[0])==report["source_sha256"]
    rows={}
    for l in gzip.decompress(trace).splitlines():
        f,w,i,r,kind,y,b,*target=json.loads(l)
        rows[f,w]=(i,kind,y,b,*target)
    assert len(rows)==report["host"]["probes"]
    return report,rows


def calculate(reject=None,flat=False):
    report,trace=load(flat)
    mod=importlib.util.spec_from_file_location("public_model",PUBLIC)
    screen=importlib.util.module_from_spec(mod)
    mod.loader.exec_module(screen)
    lanes,meta=get_grid()
    with ZipFile(ZIP) as z:
        b0=json.loads(z.read("compare.json"))["champions"][BASE]["bytes"]
    B=np.array([b0[t] for t in TS])
    P=np.array([report["targets"][t]["sum"] for t in TS])
    assert np.all(P<=65536)
    pairs=[(t,f) for t in TS for f in FN]
    old=[]; new=[]; W=[]; varies=[]; center=[]; active=[]; pre=[]; bad=[]; wrong=[]
    for t,f in pairs:
        lane=lanes[t,f]
        weight=screen.measure(screen.strata(lane),f,lambda f,s:None)
        prior=np.array([n for w,n in lane],dtype=float)
        assert np.max(np.abs(weight.sum(axis=0)-1))<2e-12
        assert np.max(np.abs(prior@weight-meta["targets"][t]["lanes"][f]["per_source"]["50"]))<2e-11
        fields=[trace[f,w] for w,n in lane]
        old.append(prior)
        W.append(weight)
        new.append([row[4+TS.index(t)] for row in fields])
        varies.append([row[1]=="varying" for row in fields])
        center.append([122<=((w>>23)&255)<=130 for w,n in lane])
        active.append([row[0]>=0 for row in fields])
        wrong.append([row[2]!=row[3] for row in fields])
        pre.append([(7 if f=="tanh" else 8) if flat else PREFIX[t][f]])
        if reject is not None:
            bad.append([row[0] in reject[f] for row in fields])
    W=np.array(W)
    old,new,varies,center,active,pre,wrong=map(np.array,(old,new,varies,center,active,pre,wrong))
    assert np.all(new-pre>0)

    def mean(a):
        return np.einsum("ij,ijk->ik",a,W)

    ref=mean(old)

    def ratio(a,size):
        speed=np.mean(np.log(mean(a)/ref)@screen.WEIGHTS)
        return float(np.exp(speed)*np.prod(((65536+size)/(65536+B))**.25))

    def allowance(a,size,sel):
        # Uniform increments x on selected words; a+x cannot go below 1.
        lo,hi=1.-a[sel].min(),128.
        if ratio(a+lo*sel,size)>.9:
            return None
        for _ in range(45):
            mid=(lo+hi)/2
            if ratio(a+mid*sel,size)<=.9:
                lo=mid
            else:
                hi=mid
        return float(lo)

    def stats(mask):
        mass=mean(mask)
        return {"mass":mass.tolist(),
                "old_contribution":mean(old*mask).tolist(),"probe_contribution":mean(new*mask).tolist()}

    def row(a,size):
        return {"total_bytes":size.tolist(),"R_free":ratio(a,size),
                "uniform_room_only_varying":allowance(a,size,varies),
                "uniform_room_only_center":allowance(a,size,center),
                "uniform_room_all_indexed":allowance(a,size,active),
                "uniform_room_all_calls":allowance(a,size,old>0),
                "R_free_extra_1pct_old_plus_transfer":ratio(a+.01*varies*(old+1),size),
                "R_free_extra_1ppm_100k":ratio(a+.1*varies,size)}

    def miss_room(cost):
        # Full 8-instruction trial, then miss transfer and second body. Assume
        # identical miss probability at every varying word and free detection.
        trial=new+8*varies
        if ratio(trial,P+4096)>.9:
            return None
        lo,hi=0.,1.
        for _ in range(48):
            mid=(lo+hi)/2
            if ratio(trial+mid*varies*(1+cost),P+4096)<=.9:
                lo=mid
            else:
                hi=mid
        return lo

    if reject is not None:
        bad=np.array(bad)
        # Relax the implementation: a rejected cell can escape after the tag
        # before paying a cell lookup, and successful cells get a free oracle.
        return {"reject_mass":mean(bad).tolist(),
                "postprobe_old_body_plus_1_front_and_old_bytes":ratio(new+bad*(old+1),P+B),
                "exit_at_tag_old_body_plus_1_front_and_old_bytes":ratio(np.where(bad,pre+old+1,new),P+B),
                "exit_at_tag_old_body_plus_1_front_bytes_only":ratio(np.where(bad,pre+old+1,new),P),
                "free_miss_free_tag_success_unpaid_R_front_bytes_only":
                    ratio(np.where(bad,old,np.minimum(old,new-pre)),P),
                "free_miss_free_choose_success_unpaid_R_front_bytes_only":
                    ratio(np.where(bad,old,np.minimum(old,new)),P)}
    sizes={"front":P,"front_plus_4k":P+4096,"old_footprint":B,"front_plus_old":P+B}
    result={"scope":"Conditional engineering proxy; all historical hard means and tail factors cancel.",
            "archive_sha256":ZS,"source_50_sha256":BASE,"public_formula_sha256":sha(PUBLIC.read_bytes()),
            "trace_sha256":report["trace_sha256"],"pairs":["/".join(p) for p in pairs],
            "groups":list(screen.GROUPS),"baseline_bytes":B.tolist(),"mean_50":ref.tolist(),
            "mean_probe":mean(new).tolist(),"n_grid_total":int(old.size),
            "sampled_mass_wrong_if_zero":mean(wrong).tolist(),
            "indexed":stats(active),"center":stats(center),"varying":stats(varies),
            "immediate":stats(~active),"primary_prefix":pre.ravel().tolist(),
            "grid_faster":np.sum(old>new,axis=1).tolist(),
            "probe":{k:row(new,s) for k,s in sizes.items()},
            "front_plus_4k_linear_cost_per_varying":{str(i):ratio(new+i*varies,P+4096) for i in (4,6,8,10)},
            "front_plus_4k_8_extra_max_uniform_miss":{"old_cost_plus_transfer":miss_room(old),
                                                    "100k_plus_transfer":miss_room(100000)},
            "free_primary_through_branch":{k:row(new-pre,s) for k,s in sizes.items()},
            "free_choose_word_both_paths_with_only_probe_bytes":ratio(np.minimum(old,new),P),
            "free_all_bytes_R_free":ratio(new,np.zeros_like(P)),
            "no_R_producer_postprobe_transfer_1_and_old_on_varying":ratio(new+varies*(old+1),P+B),
            "no_R_producer_postprobe_transfer_1_and_100k_on_varying":ratio(new+varies*100001,P+4096)}
    return result


if __name__=="__main__":
    assert sys.argv[1:] in ([],["flat"])
    r=calculate(flat=bool(sys.argv[1:]))
    (HERE/("flat-budget.json" if sys.argv[1:] else "budget.json")).write_bytes((json.dumps(r,indent=2)+"\n").encode("ascii"))
    for k,v in r.items():
        if k in {"probe","free_primary_through_branch"}:
            print(k)
            for desc,m in v.items():
                print(desc, m)
        elif k in {"mean_50","mean_probe"} or isinstance(v,float):
            print(k,v)
