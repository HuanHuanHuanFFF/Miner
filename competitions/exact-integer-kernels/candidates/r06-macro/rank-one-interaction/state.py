"""Exact exp rank-one positive case, then low alphabet and shared-anchor veto."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
import hashlib
import json
from math import floor,ceil,isqrt
import struct
from time import perf_counter

from common import HERE,t,SHA,X,M,L,U,H,SIGN,box,ri,scale,P2,hx,text,dump

Q=1<<144


def up(a,b):
    return -(-a//b)


def y_interval(m,l):
    return scale(U,box(-F(5)-F(m,16)-l*H))


def r(m,l):
    return ri(y_interval(m,l))


def exp_low_census():
    z=box(-H)
    a,b=floor(z[0]*Q),ceil(z[1]*Q)
    p,q=(tuple(fn(v*Q) for fn,v in zip((floor,ceil),x)) for x in
         (box(-F(5)),box(-F(5)-F(7,16))))
    last=None
    pending=[False,False]
    groups=[L,L]
    hist=Counter()
    h=hashlib.sha256()
    for i in range(L):
        nr=[]
        for lo,hi in (p,q):
            w=(U*lo+Q//2)//Q
            assert w==(U*hi+Q//2)//Q and (1<<23)<=w<(1<<24)
            nr.append(w)
        d=nr[0]-nr[1]
        h.update(struct.pack("<I",d))
        if last is not None:
            k=last-d
            assert k>=1
            hist[k]+=1
            for i,pair_limit in enumerate((1,2)):
                if not pending[i] and k<=pair_limit:
                    # Greedy max matching in the chain of allowed neighbors.
                    groups[i]-=1
                    pending[i]=True
                else:
                    pending[i]=False
        last=d
        p,q=((l*a//Q,up(u*b,Q)) for l,u in (p,q))
    # Relative to the one-floor matching, equality with the count of
    # unit edges proves no chain of three consecutive integers exists.
    assert L-groups[0]==hist[1] and groups[1]>1<<16
    return {"low_words":L,"distinct_required_V_at_least":groups[0],
            "distinct_required_V_even_for_closed_half_cells":groups[1],
            "successive_rank_difference_drop_hist":hist,"rank_difference_stream_sha256_only":h.hexdigest()}


def candidate(D,cs):
    # Shared row-0 error is reused, so ratio residual tolerance is 2,
    # rather than independently inflating both mixed rectangles.
    K=cs[-1]
    return all(up(D*(c-2),K)<=D*(c+2)//K for c in cs[1:-1])


def decide(c):
    m0,m7=[y_interval(k,0) for k in (0,M-1)]
    raw_max=m0[1]-m7[0]
    raw_min=m0[0]-m7[1]
    s=box(-(L-1)*H)
    assert raw_min*H*s[0]>2     # the real adjacent contrast always drops by >2
    E=[r(i,0)-r(i,L-1) for i in range(M)]
    C=[E[0]-a for a in E]
    K=C[-1]
    d=c["distinct_required_V_at_least"]
    # This works even if the exact product is in an arbitrarily biased
    # 32-bit window. A mixed difference of four products is <2^33.
    Qmax=((1<<33)//(K-2)).bit_length()-1
    u_max=(K+2)*(1<<Qmax)//(d-1)
    assert Qmax==14 and u_max==42656
    assert (raw_min-1)/64-2>u_max  # all s<=6, even with per-state error <=1/2
    small=floor((raw_max+1)/512+2)  # all s>=9
    assert not any(candidate(v,C) for v in range(1,small+1))

    pools={}
    survive={}
    for n in (7,8):
        bands=[(floor((y_interval(i,0)[0]-F(1,2))/(1<<n)),ceil((y_interval(i,0)[1]+F(1,2))/(1<<n))) for i in range(M)]
        got=set()
        tests=0
        for a in product(*(range(l,h+1) for l,h in bands)):
            tests+=1
            v=tuple(a[0]-x for x in a)
            D=v[-1]
            assert all(0<=x<=D for x in v)
            if all(abs(c*D-u*K)<=2*D for u,c in zip(v,C)):
                got.add(v)
        pools[n]={"integer_box_per_U_from_A_rank":bands,"ordinary_box_vectors_eliminated_or_surviving":tests}
        survive[n]=sorted(got)
    assert not survive[8] and len(survive[7])==1
    v=survive[7][0]
    D=v[-1]
    l0,l1=1,130239
    m=6
    cuts=[]
    for l in (l0,l1):
        a,b,c=(r(k,l) for k in (0,m,M-1))
        s0=(a-b)*D-v[m]*(a-c)
        cuts.append({"l":l,"outputs=[m0,m6,m7]":[hx(((126-8)<<23)+u) for u in (a,b,c)],
                     "rank_weighted_residual":s0,"inputs_raw":[hx((X+k*L+l)|SIGN) for k in (0,m,M-1)]})
    assert abs(cuts[0]["rank_weighted_residual"]-cuts[1]["rank_weighted_residual"])>2*D

    step=L//2-1
    ds=[r(0,j*step)-r(M-1,j*step) for j in range(3)]
    delta=ds[0]-2*ds[1]+ds[2]
    assert delta>4
    kappa=raw_min*s[0]*H*H
    span=2+2*isqrt(floor(F(8)/kappa))
    runs=up(L,span)
    return {"literal_16_bit_V_veto":d>1<<16,"unwrapped_product_fraction_bits_at_most":Qmax,
            "U_span_cap_from_V_codes_and_that_product":u_max,
            "raw_anchor_difference_bounds":text((raw_min,raw_max)),"terminal_mixed_integer_values":C,
            "raw_anchors_l0_RNE": [r(i,0) for i in range(M)],
            "raw_anchors_last_low_RNE":[r(i,L-1) for i in range(M)],
            "same_state": {"scope":"U is read from the same native-accuracy A anchor (±1/2 ULP), by a common "
                                    "dyadic drop and phase. Gifts all A/B independently in evaluator, any V values and "
                                    "any centering; each possible U code rounded either way so phase need not agree.",
                           "drops_s_le_6_have_necessary_U_span_too_large":True,
                           "drops_s_ge_9_U_span_cap":small,"no_allowed_integer_ratio_denominator_to_that_cap":True,
                           "pools_s7_s8":pools,"difference_vectors_passing_only_endpoint_necessary_test":survive,
                           "last_vector_interior_RNE_witness":{"U_normalized":v,"m":m,"raw":cuts,"strict_bound":2*D},
                           "still_unknown":"Deliberately different non-affine encoding of U, differently centered numeric state, "
                                           "additional phase and multiple products are not excluded."},
            "B_free_but_the_low_V_is_affine":{
                "three_raw_l":[0,step,2*step],"natural_rank_contrasts":ds,"mixed_second_difference":delta,
                "curvature_low_raw_ulp_lower":str(kappa),"maximum_words_per_contiguous_affine_low_piece":span,
                "necessary_contiguous_low_pieces":runs},
            "literal_storage_comparator_only":{
                "one_17_bit_V_code_per_low_word_even_just_this_row":up(L*17,8),
                "paired_exp_state_banks_4B_no_l4_tables":4096}}


def main():
    start=t.stamp();t0=perf_counter()
    c=exp_low_census()
    z=decide(c)
    r={"start":start,"end":t.stamp(),"wall_seconds":perf_counter()-t0,"source_sha256":{s:SHA((HERE/s).read_bytes()) for s in ("common.py","state.py")},
       "natural_negative_exp_row":[hx(X|SIGN),hx((X+M*L)|SIGN)],"fixed_output_binade":-8,
       "low_projection_census":c,"single_low_product":z,
       "scope":"Exact exp has rank one over reals, including centered gauge. Numerical evidence solely "
               "two natural anchor rows (low contrast) and directed finite mixed rectangles. No fitted candidate or measured ISA."}
    dump("state.json",r)
    print(c)
    print(z["same_state"])
    print(z["B_free_but_the_low_V_is_affine"])


if __name__=="__main__":
    main()
