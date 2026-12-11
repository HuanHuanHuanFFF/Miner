"""Wide opportunity screen: frozen *aggregates* and public-binade masses only."""
from collections import defaultdict
from pathlib import Path
import argparse
import hashlib
import json
import math
import zipfile

HERE=Path(__file__).resolve().parent
MEASURE=HERE.parents[1]/"r05-resume/measurement"
REF="88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
ARCHIVES={
    48762547013:"afbbc984892b216edc5cbed46bb5ecb50228f97b14aeea25028e30b74a7dc461",
    48756963948:"5e4d82b05ab37205d15aaee6f7c1220bf71c4b899af980484a29998efcc603fb",
    48755072668:"23fca8599904704734047723a341e658d65b3854d9b1a923ad7e14457e43c1df",
}
ISA=("rv32im","thumbv6m")
FN=("exp","sigmoid","tanh")
GROUP={"typical":.55,"wide":.30,"hard":.10,"uniform":.05}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def reports():
    reports={}
    by_exp={}
    for key,pin in ARCHIVES.items():
        p=MEASURE/f"artifact-{key}.zip"
        assert sha(p)==pin
        with zipfile.ZipFile(p) as z:
            # No raw per-input archive members, seed corpus, or confirmations.
            c=json.loads(z.read("compare.json"))
            ref=c["champions"][REF]
            assert ref["verdict"]=="passed" and ref["inputs_sha256"]==c["measure"]["inputs_sha256"]
            assert c["fingerprint"]["measurement"] == "2c8fd1f3a6711f0639685319fb25262b02bfecf4c6589c52cb58928270a46322"
            reports[key]=ref
            if key==48756963948:
                p=json.loads(z.read("r05-wide-profile.json"))
                assert p["source_sha256"]["base"]==REF and not p["mismatches"]
                assert p["scope"]=="exploratory signed-binade grid, not an official score or a confirmation sample"
                by_exp={(t,r["function"],r["e"],r["sign"]):r["instructions"]["base"]
                        for t in ISA for r in p["data"][t]["rows"]}
    return reports,by_exp


def mass(f,e,s,g):
    if g=="typical":
        # Continuous analytic approximation to normal->binary32; utterly
        # negligible half-ULP adjustment compared to development-grid error.
        a,b=2.**e,2.**(e+1)
        def eprob(sd):
            return (math.erf(b/(math.sqrt(2)*sd))-math.erf(a/(math.sqrt(2)*sd)))/2
        if f=="exp":
            return (.2+1.6*s)*eprob(3)
        return .8*eprob(3)+.2*eprob(1)
    if g=="uniform":
        return 1/512  # one sign and one normal binade
    if g=="wide":
        return (1/78) if -31<=e<=7 else 0.
    return 0.  # never infer Hard membership from an old comparison


def mix_score(stats, means_delta=None, size_delta=None, hard_q_delta=None):
    means_delta=means_delta or {}
    size_delta=size_delta or {}
    hard_q_delta=hard_q_delta or {}
    scores={}
    for t in ISA:
        log=0.0
        for f in FN:
            r=stats["targets"][t]["functions"][f]
            m={g: max(1.,r[g]["mean"]+means_delta.get((t,f,g),0.)) for g in GROUP}
            tail=(1+max(0.,r["hard"]["p999"]+hard_q_delta.get((t,f),0.)-20*m["typical"])/1e6)**.1
            log+=(sum(w*math.log(m[g]) for g,w in GROUP.items())+math.log(tail))/3
        s=stats["bytes"][t]+size_delta.get(t,0)
        scores[t]=math.exp(log)*math.sqrt(1+s/65536)
    scores["overall"]=math.sqrt(math.prod(scores.values()))
    return scores


def scenario(ref,by_exp,bands,cost,added_bytes=0,groups=("wide",),miss_insns=0,oracle=False):
    delta={}
    for t in ISA:
        for f in FN:
            for g in GROUP:
                dp=0.
                p=0.
                if g in groups:
                    if g=="wide":
                        study=sum(by_exp[t,f,e,s]["mean"]/78 for e in range(-31,8) for s in (0,1))
                        frozen=ref["targets"][t]["functions"][f][g]["mean"]
                        scale=(frozen-1)/(study-1)
                    else:
                        scale=1.
                    for e in bands[f]:
                        for s in (0,1):
                            ww=mass(f,e,s,g)
                            prev=1+scale*(by_exp[t,f,e,s]["mean"]-1)
                            d=cost-prev
                            if oracle:
                                d=min(0.,d)
                            dp+=ww*d
                            p+=ww
                delta[t,f,g]=dp+miss_insns*(1-p)
    return mix_score(ref,delta,{t:added_bytes for t in ISA})


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.parse_args()
    refs,by_exp=reports()
    ranges={
      "historical_sparse_union":{"exp":range(-25,-18),"sigmoid":range(0),"tanh":range(-12,-7)},
      "tiny_all_three_-31_to_-19":{f:range(-31,-18) for f in FN},
      "aligned_lane_-31_to_-14":{f:range(-31,-13) for f in FN},
      "aligned_lane_-31_to_-10":{f:range(-31,-9) for f in FN},
      "wide_register_-31_to_-6":{f:range(-31,-5) for f in FN},
      "whole_Wide":{f:range(-31,8) for f in FN},
    }
    output={"status":"PASS","scope":"conditional averages estimated by frozen independent binade summary; not official S",
            "calibration":"scale above-one development counts to each frozen Wide mean; Typical/Uniform raw estimates; floor means at 1",
            "source_sha256":REF,"archives_sha256":ARCHIVES,
            "score_weight":GROUP,"wide_exponents_inclusive":[-31,7],"mass_per_signed_wide_binade":1/78,
            "equal_wide_mean_ratio_for_10pct_package_if_wide_only":0.9**(1/.3),
            "baseline":{},"scenarios":{}}
    for aid,ref in refs.items():
        base=mix_score(ref)
        assert abs(base["overall"]-ref["scores"]["overall"]["S"])<1e-10
        output["baseline"][aid]={"scores":base,"size":{t:ref["bytes"][t] for t in ISA},
             "retired_group_means":{t:{f:{g:ref["targets"][t]["functions"][f][g]["mean"] for g in GROUP}
                                     for f in FN} for t in ISA}}
    for name,bands in ranges.items():
        rep={"bins":{f:list(e) for f,e in bands.items()},
             "mass":{f:{g:sum(mass(f,i,s,g) for i in bands[f] for s in (0,1))
                       for g in ("wide","typical","uniform")} for f in FN},
             "zero_dispatch_and_bytes":{}, "wide_group_10pct_budget":{}}
        for aid,ref in refs.items():
            prev=ref["scores"]["overall"]["S"]
            c={}
            for cost in (1,4,6,8,10,12,16):
                for gs in (("wide",),("typical","wide","uniform")):
                    a=scenario(ref,by_exp,bands,cost,groups=gs,oracle=True)
                    c[f"{cost}|{'-'.join(gs)}"]=1-a["overall"]/prev
            rep["zero_dispatch_and_bytes"][aid]=c
            def f(c):
                return scenario(ref,by_exp,bands,c,groups=("wide",),oracle=True)["overall"]
            lo,hi=1.,max(v["mean"] for v in by_exp.values())
            if f(lo)>prev*.9:
                b=None
            else:
                for _ in range(50):
                    mid=(lo+hi)/2
                    if f(mid)<=prev*.9: lo=mid
                    else: hi=mid
                b=lo
            rep["wide_group_10pct_budget"][aid]=b
        output["scenarios"][name]=rep
    (HERE/"envelope.json").write_text(json.dumps(output,indent=2)+"\n",encoding="ascii")
    for name,v in output["scenarios"].items():
        y=v["zero_dispatch_and_bytes"][48762547013]
        print(name,["".join(f"{y[f'{c}|{g}']:.2%} ") for c in (1,6,10)
                   for g in ("wide","typical-wide-uniform")],v["wide_group_10pct_budget"])


if __name__=="__main__":
    main()
