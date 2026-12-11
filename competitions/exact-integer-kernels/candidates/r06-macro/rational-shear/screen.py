"""Adaptive natural row, exact event counts and b-independent curvature bounds."""
from collections import Counter
from decimal import Decimal,localcontext
from fractions import Fraction as F
from functools import lru_cache
import math
from time import perf_counter

from common import HERE,t,SHA,SIGN,M,XL,XH,EY,Y0,A,B,H,U,P2,CUTS
from common import hx,x,sround,s_floor,dump


@lru_cache(None)
def expbox(v):
    with localcontext(prec=86):
        z=Decimal(v.numerator)/Decimal(v.denominator)
        assert F(z)==v
        y=z.exp()
        return F(y.next_minus()),F(y.next_plus())


def cut(p):
    l,r=XL,XH
    assert expbox(x(l))[1]<p<expbox(x(r))[0]
    while r-l>1:
        m=(l+r)//2
        a,b=expbox(x(m))
        if p<a:
            r=m
        else:
            assert b<p
            l=m
    return r


def point(w,l):
    i=w-l
    y=tuple(v*(-U) for v in reversed(expbox(-x(w))))
    n=sround(y)
    a=Y0-n
    q,k=divmod(i,B)
    j=s_floor(tuple(B*v+B//2-A*i for v in y))
    assert a>>23==127+EY
    assert n==(A*i+j)//B
    assert n-A*q==(A*k+j)//B
    return {"common_raw":hx(w),"real_input_raw":hx(w|SIGN),"offset":i,"q":q,"k":k,
            "correct_RNE":hx(a),"oriented_raw_rank":n,"R_k":n-A*q,"common_fine_J":j}


def peak_traps(lo,mid,hi):
    groups=[]
    n=hi-lo
    for k in range(B):
        j=lo+k+((mid-1-lo-k)//B)*B
        v=lo+k+((hi-1-lo-k)//B)*B
        w=[lo+k,j,j+B,v]
        s=[point(p,lo) for p in w]
        vals=[d["R_k"] for d in s]
        top=max(vals[1:3])
        up,down=top-vals[0],top-vals[-1]
        assert up>0 and down>0
        groups.append({"k":k,"certifying_natural_words":s,"q_length":(v-lo-k)//B+1,
                       "up_unit_events":up,"down_unit_events":down,"zero_steps":(v-lo-k)//B-up-down,
                       "events":up+down,"left_raw_span":j-lo-k,"right_raw_span":v-(j+B)})
    s=[point(p,lo) for p in (lo,mid-1,mid,hi-1)]
    v=[d["common_fine_J"] for d in s]
    top=max(v[1:3])
    up,down=top-v[0],top-v[-1]
    assert up>0 and down>0
    common={"certifying_natural_words":s,"i_length":n,"up_unit_events":up,"down_unit_events":down,
            "zero_steps":n-1-up-down,"events":up+down,"left_raw_span":mid-1-lo,"right_raw_span":hi-1-mid}
    assert sum(v["q_length"] for v in groups)==n
    return groups,common


def period_test(g,factors):
    # All shifts P that repeat d times: d * floor(span/(dP)) * P fits.
    # Each lag has raw length >= span/(2d); correct ranks cannot annul d-th differences.
    details={}
    for name,row,s in g:
        ds={}
        for side in ("left","right"):
            span=row[side+"_raw_span"]
            cd={}
            for d in (2,3):
                m=s*3*H**(d-1)
                z=m*F(span,2*d)**d
                limit=(1<<d)//2
                assert z>limit
                threshold=2*d*(limit/float(m))**(1/d)
                cd[d]={"lower_true_difference_for_every_repeatable_period":str(z),
                       "maximum_rounding_error":limit,"approx_upper_allowed_repeated_span":threshold,
                       "all_P_with_at_least_d_complete_periods_vetoed":True}
            ds[side]=cd
        details[name]=ds
    return details


def volume():
    # Holds even if one threshold stores a jump of arbitrary size.
    rec={}
    for e in range(-5,3):
        S=1<<(12-e)
        # At the lower binary32 word of a binade, a real value just below
        # it can round up. The lower neighbor has half its grid spacing.
        kappa=(M-F(1,4))*P2(2*(e-23))
        assert kappa*(S+1)**2>2>=kappa*S*S
        T=2+2*S
        count=(M+T-1)//T
        rec[e]={"D_e_for_integer_raw_lag":S,"kappa_raw_ulp_lower":str(kappa),
                "raw_words_per_literal_run_upper_even_for_b1":T,"min_literal_bytes_for_full_input_binade_per_sign":count}
    tot=sum(q["min_literal_bytes_for_full_input_binade_per_sign"] for q in rec.values())
    return {"per_input_e":rec,"negative_exp_only":tot,"both_exp_signs_full_e_minus5_to_2":2*tot,
            "both_exp_signs_only_e1_e2":sum(2*rec[e]["min_literal_bytes_for_full_input_binade_per_sign"] for e in (1,2)),
            "scope":"Disjoint whole rows at fixed input/output binade, arbitrary a and b>=1, any row width, "
                    "one explicit byte per nonempty residue initial run or change, no pooling. Common fine J with "
                    "one explicit byte per run also obeys the b=1 (generous) bound."}


def portal(rows,c):
    ev=sum(z["events"] for z in rows)
    bit_bytes=(ev+7)//8
    ib=c["events"]
    max_half=max(u[f"{s}_unit_events"] for u in rows for s in ("up","down"))
    min_half=min(u[f"{s}_unit_events"] for u in rows for s in ("up","down"))
    return {"independent_residue_events":ev,"common_fine_events":ib,
            "only_one_bit_per_independent_literal_event_bytes":bit_bytes,
            "only_one_bit_per_common_literal_event_bytes":(ib+7)//8,
            "all_monotone_residue_half_distinct_run_counts":[min_half+1,max_half+1],
            "binary_comparison_worst_case_depth_even_with_side_and_k_given_for_each_half":min_half.bit_length(),
            "two_literal_threshold_binary_search_target_instruction_floor_for_that_deep_path":[2*min_half.bit_length(),3*min_half.bit_length()],
            "target_floor_scope":"For ordinary comparison search with one load/threshold, one variable-threshold "
                                 "branch RV, compare + branch M0+. Worst path, not mean, not actual target run or "
                                 "general decoder bound. All other work gifted.",
            "7q_max":A*max(z["q_length"]-1 for z in rows),
            "row_offset_times_7_max":A*(c["i_length"]-1)}


def main():
    st=t.stamp();t0=perf_counter()
    cs=[cut(p) for _,p in CUTS]
    cl,lo,mid,hi=cs
    assert XL<cl<=lo<mid<hi<XH and lo==cl+1
    at={name:{"first_common_raw":hx(w),"ratio":str(p),
              "before_bound":list(map(str,expbox(x(w-1)))),"after_bound":list(map(str,expbox(x(w))))}
        for (name,p),w in zip(CUTS,cs)}
    r,j=peak_traps(lo,mid,hi)
    n=hi-lo
    assert (n-1)*n>1<<32
    out={"start":st,"sources_sha256":{s:SHA((HERE/s).read_bytes()) for s in ("common.py","screen.py")},
         "frozen_choice":{"a":A,"b":B,"input_exp":1,"exp_input_sign":-1,"output_exp":EY,
                          "reason":"first nontrivial shift-and-mask modulus, one moderate 7/2 derivative target; "
                                   "one maximal connected unit-step strip on that chart, no denominator or width sweep"},
         "adaptive_row":{"cuts":at,"raw_common_half_open":[hx(lo),hx(hi)],"raw_negative_input_half_open":[hx(lo|SIGN),hx(hi|SIGN)],
                         "real_slope_at_endpoints": [list(map(str,tuple(32*v for v in expbox(-x(w))))) for w in (lo,hi-1)],
                         "N":n,"rows":r,"common_J":j},
         "literal_volume_for_all_adaptive_widths":volume(),
         "period_law":period_test([(f"k{u['k']}",u,1) for u in r]+[("shared_J",j,B)],(1,B)),
         "conditional_cost_gates":portal(r,j),
         "generic_quotient_certified_low_product_failure_for_this_span":{
             "kind":"ceil reciprocal m=ceil(2^p/b), universal sufficient 2^p>=b*N",
             "min_product_for_that_reciprocal_certificate_at_i_last":(n-1)*n,
             "free_shift_case_b_power_of_two_not_subject_to_that_rule":True}}
    out["end"]=t.stamp()
    out["wall_seconds"]=perf_counter()-t0
    dump("screen.json",out)
    print("Adaptive row",out["adaptive_row"]["raw_negative_input_half_open"],"words",n)
    print("Cost gates",out["conditional_cost_gates"])
    print("Literal choices",out["literal_volume_for_all_adaptive_widths"]["both_exp_signs_full_e_minus5_to_2"])


if __name__=="__main__":
    main()
