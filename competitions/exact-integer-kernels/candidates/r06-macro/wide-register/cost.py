"""Translate complete dev paths into a charged package proxy (not a score)."""
from collections import defaultdict
from pathlib import Path
import gzip
import json
import math
import struct

from envelope import HERE, FN, GROUP, ISA, mass, mix_score, reports, sha


def prior_bin(e):
    return -126 if e < -31 else e


def new_bin(e):
    if -126 < e < -31:
        return -126
    if e>7 and e!=128:
        return 8
    return e


def load_rows(report):
    out={}
    raw_counts={}
    for t in ISA:
        data=report["target"][t]
        rows={(r["function"],r["e"],r["sign"]):r["paths"] for r in data["rows"]}
        p=HERE/data["trace"]
        assert data["trace_sha256"]==sha(p)
        raw=gzip.decompress(p.read_bytes())
        vals=defaultdict(list)
        for idx,w,r,n in struct.iter_unpack("<IIII",raw):
            if r:
                vals[FN[idx],((w>>23)&255)-127,w>>31].append(n)
        out[t]=rows
        raw_counts[t]=vals
    return out,raw_counts


def projected(r,by_exp,t,f,g,e,s):
    b=by_exp.get((t,f,prior_bin(e),s))
    if b is None:
        return (1.,r["targets"][t]["functions"][f][g]["mean"],r["targets"][t]["functions"][f][g]["max"])
    scale=1.
    if g=="wide":
        av=sum(by_exp[t,f,i,j]["mean"]/78 for i in range(-31,8) for j in (0,1))
        frozen=r["targets"][t]["functions"][f]["wide"]["mean"]
        scale=(frozen-1)/(av-1)
    return tuple(1+(b[k]-1)*scale for k in ("min","mean","max"))


def coupling(hits,n,old):
    """Most favorable pairing when only a conditional min/mean/max is known.

    Convexity bounds each free-swap saving by its endpoint-linear chord.
    The mean constraint then allocates the high-side envelope to the largest
    differences first, allowing fractional allocation and free skipping.
    """
    lo,mu,hi=old
    base=sum(max(0.,lo-i) for i in hits)
    if lo==hi:
        return base/n
    weights=sorted((max(0.,hi-i)-max(0.,lo-i) for i in hits),reverse=True)
    budget=n*(mu-lo)/(hi-lo)
    k=max(0,min(len(weights),int(budget)))
    gain=base+sum(weights[:k])
    if 0<=k<len(weights):
        gain+=(budget-k)*weights[k]
    return gain/n


def word_potential(r,report,profile,rows,traces):
    opt={}
    cou={}
    clean={}
    full={}
    hardq={}
    numbers={}
    for t in ISA:
        for f in FN:
            ext=min(v["outside"]["min"] for (fn,_,_),v in rows[t].items() if fn==f and "outside" in v)
            for g in GROUP:
                m0=r["targets"][t]["functions"][f][g]["mean"]
                if g=="hard":
                    # No per-word Hard observations. 'Full' charges only
                    # the cheapest outsider prefix as an explicit sensitivity.
                    opt[t,f,g]=clean[t,f,g]=cou[t,f,g]=0.
                    full[t,f,g]=hardq[t,f]=ext+1
                    continue
                best=mx=0.
                d0=d1=0.
                hit=eligible=all_front=old_replaced=0.
                for e in range(-127,129):
                    for s in (0,1):
                        p=mass(f,e,s,g)
                        if not p:
                            continue
                        key=f,new_bin(e),s
                        st=rows[t][key]
                        n=st["all"]["n"]
                        whole=st["all"]["mean"]
                        hits=st.get("certified",{}).get("n",0)
                        keep=hits/n
                        support=projected(r,profile,t,f,g,e,s)
                        old=support[1]
                        # Endpoint-domain misses *and* rounding misses charge
                        # the entire probe. On fallback, charge original
                        # conditional historical flow (not exact-c's 100k+).
                        pre=whole-keep*old
                        d1+=p*(pre+1.)  # optimistic wrapper overhead reserve
                        all_front+=p*whole
                        hit+=p*keep
                        old_replaced+=p*keep*old
                        if e<=-6:
                            eligible+=p
                            d0+=p*pre
                        # Ideal per-word selection against the old conditional
                        # mean. No dispatch, no unresolved overhead, no bytes.
                        accepted=traces[t].get(key,())
                        best+=p*sum(min(0.,v-old) for v in accepted)/n
                        mx-=p*coupling(accepted,n,support)
                opt[t,f,g]=best
                cou[t,f,g]=mx
                clean[t,f,g]=d0
                full[t,f,g]=d1
                numbers[f"{t}/{f}/{g}"]=dict(frozen_mean=m0,domain_mass=eligible,certified_mass=hit,
                    probe_instructions_mean=all_front,old_charged_replaced_mean=old_replaced,
                    oracle_mean=m0+best,coupling_best_mean=m0+mx,inherited_outer_guard_mean=m0+d0,
                    all_prefix_and_old_fallback_mean=m0+d1)
    rows={
      "all_calls_charged_historical_conditional_fallback":mix_score(r,full,{t:report["target"][t]["code_and_tables"] for t in ISA},hardq),
      "free_outside_dispatch_charge_reject_inside":mix_score(r,clean,{t:report["target"][t]["code_and_tables"] for t in ISA}),
      "free_per_word_choose_old_or_certified_mean":mix_score(r,opt),
      "free_and_best_coupling_under_dev_binade_cost_support":mix_score(r,cou),
    }
    ref=mix_score(r)["overall"]
    return {"scenarios":{k:dict(v,ratio_to_frozen=v["overall"]/ref) for k,v in rows.items()},
            "lanes":numbers}


def main():
    src=HERE/"verify.json"
    report=json.loads(src.read_bytes())
    assert report["status"]=="PASS"
    b,profile=reports()
    for t in ISA:
        for f in FN:
            for s in (0,1):
                assert all(profile[t,f,i,s]==profile[t,f,-126,s] for i in (-100,-64,-31))
    rows,traces=load_rows(report)
    results={k:word_potential(r,report,profile,rows,traces) for k,r in b.items()}
    doc={"status":"PASS","scope":"blind historical group/conditional proxy, no benchmark inputs or official score",
         "bodies":"actual C-equivalent LLVM probe exit counts; no fixed frontend and no exact-c body on target",
         "verified_probe_sha256":sha(src),
         "assumptions":{
             "fallback":"charges full fallback-path probe plus historical #50 signed-binade mean; "
                        "not precise conditional old/actual fallback counts and not #50 legality",
             "wide_calibration":"historical signed-binade probe costs above one scaled to reproduce frozen Wide means",
             "uniform_low_bins":"reuse e=-126 observations for e<-31 after checking prior e=-126,-100,-64,-31 agree",
             "all_calls_charged_hard":"no hard savings, cheapest outside prefix plus one wrapper instruction",
             "free_dispatch_hard":"Hard frozen; no actual success/fallback overlap assumed",
             "free_select":"compares each observed accepted instruction count to its full-binade historical mean; "
                           "not a true paired oracle or an information-theoretic bound",
             "best_coupling":"use old conditional development min/mean/max, assign slow cases as "
                             "favorably as possible against accepted new costs at fixed mean; observed min/max "
                             "are not universal caps on all old inputs",
             "layout":"whole isolated .text/.rodata charged as additive in full/clean; no target link gate",
         },"estimated":results}
    (HERE/"cost.json").write_text(json.dumps(doc,indent=2)+"\n",encoding="ascii")
    for k,v in results.items():
        print(k,[(q,round(r["ratio_to_frozen"],6)) for q,r in v["scenarios"].items()])


if __name__=="__main__":
    main()
