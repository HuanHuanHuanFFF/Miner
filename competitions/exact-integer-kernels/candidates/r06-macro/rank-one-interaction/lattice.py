"""Veto arbitrary integer factors in a common 32-bit product window."""
from fractions import Fraction as F
import json
from time import perf_counter

from common import HERE,t,SHA,X,L,M,SIGN,hx,text,dump
from state import r,up

# Each triple of mid anchors is (0, m, 7). The two column pairs in
# a witness provide the lower and upper bounds on a shared ratio.
CASES=((1,2189,127502,3768,129730),
       (2,3457,129934,351,129800),
       (3,783,130384,243,130448),
       (4,3448,127502,1568,128702),
       (5,1947,128956,1110,130330))


def witness(m,a,b,c,d):
    def delta(e,f):
        vals=[]
        for l in (e,f):
            p,q,r0=(r(k,l) for k in (0,m,M-1))
            z={"raw_inputs":[hx((X+k*L+l)|SIGN) for k in (0,m,M-1)],
               "correct_RNE_words":[hx(((126-8)<<23)+z) for z in (p,q,r0)],
               "l":l,"d_m":p-q,"d_7":p-r0}
            vals.append(z)
        y,z=vals
        return vals,y["d_m"]-z["d_m"],y["d_7"]-z["d_7"]
    e,n,h=delta(a,b)
    f,w,j=delta(c,d)
    assert h>0 and j>0
    lo,hi=F(n-2,h),F(w+2,j)
    assert 0<lo<hi<1
    return (lo,hi),{"m":m,"lower_words":e,"upper_words":f,"closed_ratio":text((lo,hi))}


def main():
    st=t.stamp();t0=perf_counter()
    p=(HERE/"state.json").read_bytes()
    z=json.loads(p)
    low=z["low_projection_census"]
    n=low["distinct_required_V_at_least"]
    nz=low["distinct_required_V_even_for_closed_half_cells"]
    # Every cluster of successive unit drops has just one edge at most.
    # Thus even closed half-cells cannot group THREE consecutive contrasts.
    assert L-n==low["successive_rank_difference_drop_hist"]["1"]
    K=z["single_low_product"]["terminal_mixed_integer_values"]
    assert all(2<v<K[-1]-4 for v in K[1:-1])
    cap={mode:(1<<33)//(cnt-1) for mode,cnt in (("floor",n),("closed_half_cell",nz))}
    assert cap=={"floor":71991,"closed_half_cell":109435}
    D={mode:list(range(1,v+1)) for mode,v in cap.items()}
    w=[]
    for m,a,b,c,d in CASES:
        (l,h),q=witness(m,a,b,c,d)
        for mode,S in D.items():
            D[mode]=[u for u in S if up(u*l.numerator,l.denominator)<=u*h.numerator//h.denominator]
        q["remaining_integer_U_spans"]={mode:len(x) for mode,x in D.items()}
        q["listed_small_remaining_sets"]={mode:S if len(S)<=10 else None for mode,S in D.items()}
        w.append(q)
    assert not any(D.values())
    out={"start":st,"end":t.stamp(),"wall_seconds":perf_counter()-t0,"state_sha256":SHA(p),
         "driver_sha256":SHA((HERE/"lattice.py").read_bytes()),"U_span_cap_for_any_fixed_real_product_scale":cap,
         "closed_half_cells_no_three_consecutive_rank_contrasts":True,
         "finite_witnesses":w,"scope":"Free real A and B, arbitrary signed integer U and V, any fixed positive "
         "real product scale, half-open floor and alternatively closed half-cells. In the closed cell, "
         "a code may cover two contrasts separated by 2, but not three actual contrasts. "
         "Every exact integer product has to fit some common 32-bit-width interval. "
         "Denominator intervals are a finite infeasibility proof, not a parameter or table fit."}
    dump("lattice.json",out)
    print("integer U cap",cap,"survivors",[p["remaining_integer_U_spans"] for p in w])


if __name__=="__main__":
    main()
