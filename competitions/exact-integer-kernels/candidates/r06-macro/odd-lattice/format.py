"""Exact interval/word-format audit; no extra producer search or target tuning."""
from fractions import Fraction as F
import json
from collections import Counter

from probe import HERE, LO, HI, SIGN, B32, Q, t, deficit
from check import charts, odd, word_model


def thresholds(lo, hi, k):
    return (Q*hi+(1<<(k-1)))//(1<<k) - (Q*lo+(1<<(k-1)))//(1<<k)


def exponent_deficit(w):
    a,b=deficit(w)
    return t.binade(a)


def ordinal(dlo, dhi):
    switch={F(2)**e for e in range(-7,-1)} | {
        (1-F(2)**e)/2 for e in range(-6,0)}
    cuts=sorted({dlo,dhi}|{v for v in switch if dlo<v<dhi})
    spans=[]
    sums=Counter()
    for a,b in zip(cuts,cuts[1:]):
        md=(a+b)/2
        kd,kt=charts((md,md))
        assert max(kd,kt)==8 and min(kd,kt)<8
        if a in switch:
            assert ((Q*a)//1)%512==0
        if b in switch:
            assert ((Q*b)//1)%512==0
        ks=kd,kt,9
        counts=[thresholds(a,b,k) for k in ks]
        spans.append({"D_lower_decimal":float(a),"D_upper_decimal":float(b),
                      "kD":kd,"kT":kt,"fixed_Q_needed_in_this_chart":35-min(kd,kt),
                      "negative_tanh_positive_threshold_counts":counts})
        sums.update(dict(zip(("sigmoid-","tanhmag","sigmoid+"),counts)))
    return sums,spans


def main():
    start=t.stamp()
    raw=(HERE/"receipt.json").read_bytes()
    cert=json.loads(raw)
    d_lo,d_hi=deficit(HI),deficit(LO)
    y_lo=1-2*d_hi[1]
    y_hi=1-2*d_lo[0]
    assert F(1,256)<d_lo[0]<d_lo[1]<F(1,128)
    assert F(1,128)<y_lo<1-2*d_hi[0]<F(1,64)
    assert F(1,4)<d_hi[0]<d_hi[1]<F(1,2)
    assert F(1,2)<1-2*d_lo[1]<y_hi<1
    # Global room for the largest certified approximation error on both
    # sides, all possible odd-bit corrections, and the final half-ULP.
    radius=max(s["error_radius_max_ticks"] for s in cert["modes"].values())
    assert 2*radius+257 < d_lo[0]*Q < d_hi[1]*Q < B32-(2*radius+257)
    spans, records = ordinal(d_lo[0],d_hi[1])
    bound,_ = ordinal(d_lo[1],d_hi[0])
    assert bound==spans
    c = Counter()
    for fn,mask,name in (("sigmoid",SIGN,"sigmoid-"),("tanh",0,"tanhmag"),("sigmoid",0,"sigmoid+")):
        words=[]
        for d in (d_lo,d_hi):
            kd,kt=charts(d)
            words.append(word_model(odd(d,33),kt if fn=="tanh" else kd,fn,mask))
        c[name]=abs(words[1]-words[0])
    assert c==spans
    distinct=1+sum(c.values())
    assert 1<<26<distinct<1<<27
    result={"scope":"analytic continuous D range, no score samples, not any producer cost",
            "start":start,"end":t.stamp(),
            "check_receipt_sha256":t.sha(raw),"script_sha256":t.sha((HERE/"format.py").read_bytes()),
            "unsigned_headroom_extra_ticks_checked":2*radius+257,
            "three_actual_midpoint_families_disjoint":True,
            "closed_span_exact_count_by_output":spans,
            "chart_count":len(records),"per_chart":records,
            "joint_RNE_cells_continuous":distinct,
            "ceil_log2_joint_RNE_cells":(distinct-1).bit_length(),
            "reading":"An ordinal for arbitrary continuous estimates with known charts is small, "
                      "not evidence that the ordinal is cheap to produce or decode."}
    (HERE/"format-receipt.json").write_bytes((json.dumps(result,indent=2)+"\n").encode("ascii"))
    print(distinct, result["ceil_log2_joint_RNE_cells"], len(records), spans)


if __name__=="__main__":
    main()
