"""Independent outward series for the bank, exact quotient recovery and cost replay."""

import argparse
from collections import Counter
from fractions import Fraction as F
import gzip
import importlib.util
import json
import math
from pathlib import Path
from zipfile import ZipFile

import numpy as np

from check import ARC, ARC_SHA, MODES, REFERENCE, archive
from design import B, HERE, MASK, N, Q, SCALE, save, sha


def true_exp_box(x):
    t=s=F(1)
    p=abs(x)/16
    assert p<=F(1,2)
    for k in range(1,29):
        t*=p/k
        s+=t
    u=s+t*p/29/(1-p/30)
    a,b=s**16,u**16
    return (1/b,1/a) if x<0 else (a,b)


def fp_exp(v):
    k=v.numerator.bit_length()-v.denominator.bit_length()
    return k if v>=F(2)**k else k-1


def bank_audit(ref):
    count=Counter()
    for n,(rank,m,packet) in enumerate(ref["bank"]):
        s,j=divmod(n,N)
        c=F(2*j+3,64)*(-1 if s else 1)
        L=true_exp_box(c-F(1,64))
        H=true_exp_box(c+F(1,64))
        b0,b1=map(fp_exp,(L[0],H[1]))
        if b0!=b1:
            assert not any((rank,m,packet))
            count["true_binade_seams"]+=1
            continue
        v=tuple(x*F(2)**(23-b0) for x in true_exp_box(c))
        assert 1<<23<=m<1<<24
        assert round(v[0])==m==round(v[1])
        offs=F(126+b0)*(1<<23)
        zz=tuple(offs+x*F(63,64)+F(1,2) for x in v)
        P=rank*256+packet%256
        assert F(P,256)<=zz[0]<=zz[1]<F(P+1,256)
        assert packet//256==(m%SCALE)%MASK
        count["verified_active_records"]+=1
    assert count=={"true_binade_seams":22,"verified_active_records":488}
    return dict(count)


def lift_audit(cap):
    # Every possible signed folded difference under the frozen high cap.
    count=0
    hs=0
    for h in range(cap+1):
        for k in range(-2,3):
            d=h+k*MASK
            if abs(d)>2*MASK:
                continue
            t=(d+2*B+3)//B
            assert t==k+2
            for s in (0,1):
                y=(2*(d+t)+s)%B
                assert 2*h+s==y-4
                count+=1
            hs+=1
    assert hs*2==count
    # Two admissible packets have the same native product low word, but
    # not the same full quotient (not an impossibility for other algorithms).
    a,b=((u,1<<16,0) for u in (0,1<<16))
    n,m=(u*v+d for u,v,d in (a,b))
    assert n%(1<<32)==m%(1<<32) and n//Q==0 and m//Q==2
    return {"H_cap":cap,"allowed_signed_fold_differences":hs,"both_q31_phase_bits":count,
            "low_word_collision_with_distinct_quotient":[n,m]}


def cost(report,include_summary=False):
    frozen=HERE.parent/"central-budget/screen.py"
    src=frozen.read_bytes()
    pin="aa275c653fbbf93dbae82e57238cb63612eecc4dd77358756fb59b6e1543260a"
    assert sha(src)==pin
    s=importlib.util.spec_from_file_location("fr_central",frozen)
    v=importlib.util.module_from_spec(s)
    s.loader.exec_module(v)
    old,h=archive()
    frozen=None
    compare_hash=None
    if include_summary:
        # Explicit separate replay of size/Hard GROUP SUMMARY; this is
        # not needed for the arithmetic, C, target, or dev-count checks.
        with ZipFile(ARC) as z:
            summary=z.read("compare.json")
        compare_hash=sha(summary)
        meta=json.loads(summary)
        assert meta["fingerprint"]["measurement"]=="2c8fd1f3a6711f0639685319fb25262b02bfecf4c6589c52cb58928270a46322"
        prior=meta["champions"][REFERENCE]
        frozen={
            "bytes":[prior["bytes"][a] for a in v.TARGETS],
            "hard":{(a,f):{k:prior["targets"][a]["functions"][f]["hard"][k] for k in ("mean","p999")}
                    for a in v.TARGETS for f in v.FUNCTIONS},
        }
    gz=(HERE/"trace.jsonl.gz").read_bytes()
    st=report["target"]
    assert sha(gz)==st["trace_sha256"]
    raw=gzip.decompress(gz)
    assert sha(raw)==st["plain_sha256"]
    grid={}
    for l in raw.splitlines():
        a,w,y,t,c,r,b=json.loads(l)
        k=(a,int(w,16))
        assert k not in grid
        grid[k]=(int(y,16),t,c,r,b)
    means={}
    mix={m:{} for m in MODES}
    free={m:{} for m in MODES}
    for (arch,f),items in old.items():
        xs=[(w,n) for w,(z,n) in items.items()]
        ws=v.measure(v.strata(xs),f,lambda f,s:None)
        c0=np.array([n for w,n in xs])
        lane=(arch,f)
        means[lane]=c0@ws
        assert np.allclose(means[lane],h["targets"][arch]["lanes"][f]["per_source"]["50"],atol=2e-11,rtol=0)
        for k,m in enumerate(MODES):
            if f!="exp":
                mix[m][lane]=free[m][lane]=means[lane]
                continue
            charged=[]
            gifted=[]
            for w,n in xs:
                y,t,c,r,p=grid[arch,w]
                assert n==p and ((t=="hit")==bool(y))
                b=(c,r)[k]
                if y:
                    assert y==items[w][0]
                charged.append(b if y else n+b)
                gifted.append(min(n,b) if y else n)
            mix[m][lane]=np.array(charged)@ws
            free[m][lane]=np.array(gifted)@ws

    def score(ms,bs):
        log0=0.
        for (a,f),q in ms.items():
            log0+=float(np.log(q)@v.WEIGHTS)
            if frozen:
                hard=frozen["hard"][a,f]
                log0+=.1*math.log(hard["mean"])
                log0+=.1*math.log1p(max(0.,hard["p999"]-20*q[0])/1e6)
        return math.exp(log0/6)*math.prod((1+u/65536)**.25 for u in bs)
    old_total=score(means,frozen["bytes"] if frozen else [])
    r={}
    for m in MODES:
        bm=[8192,8192] if frozen else []
        r[m]={
            "charged_all_attempts_and_pinned_old_cost_on_declines":score(mix[m],bm)/old_total,
            "free_wordwise_choice_no_dispatch":score(free[m],bm)/old_total,
            "exp_mean_by_target_charged_attempts_plus_old_on_declines":{
                a:mix[m][a,"exp"].tolist() for a in v.TARGETS},
        }
    scope=("Conditional engineering model: frozen Hard group aggregates and tail formula, hypothetical "
           "8 KiB whole package on each target." if frozen else
           "Development instruction-count proxy only; no Hard, tail, or code size term; keep 0.55/0.30/0.05 weights.")
    return {"scope":scope+" Original other two functions; no target fallback execution.",
            "group_order":["Typical","Wide","Uniform"],"old_exp_means":{a:means[a,"exp"].tolist() for a in v.TARGETS},
            "same_word_old_proxy":old_total,"central_helper_sha256":pin,"archive_sha256":ARC_SHA,
            "optional_frozen_group_summary_sha256":compare_hash,"public_50_source_sha256":REFERENCE,"scenarios":r}


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False,description=__doc__)
    parser.add_argument("--frozen-summary",action="store_true",
                        help="separately price the old size and Hard group summaries in compare.json")
    args=parser.parse_args()
    ps={n:(HERE/(n+".json")).read_bytes() for n in ("design","emit","check")}
    d,e,c=(json.loads(ps[n]) for n in ("design","emit","check"))
    assert e["design_sha256"]==sha(ps["design"]) and c["emit_sha256"]==sha(ps["emit"])
    for a,v in c["target"]["targets"].items():
        assert v["asm_sha256"]==sha((HERE/f"probe-{a}.s").read_bytes())
    if args.frozen_summary:
        p={"source_check_sha256":sha(ps["check"]),"driver_sha256":sha(Path(__file__).read_bytes()),
           "cost":cost(c,include_summary=True)}
        save("aggregate-cost.json",p)
        print(json.dumps(p["cost"]["scenarios"]))
        return
    report={"status":"PASS","parent_receipts_sha256":{k:sha(r) for k,r in ps.items()},
            "driver_sha256":sha(Path(__file__).read_bytes()),
            "bank_independent_positive_series":bank_audit(d),
            "direct_high_lift_independent_replay":lift_audit(d["proof"]["maximum_numerator_upper_u32"]),
            "cost":cost(c)}
    save("audit.json",report)
    print(json.dumps(report["direct_high_lift_independent_replay"]))
    print(json.dumps(report["cost"]["scenarios"]))


if __name__=="__main__":
    main()
