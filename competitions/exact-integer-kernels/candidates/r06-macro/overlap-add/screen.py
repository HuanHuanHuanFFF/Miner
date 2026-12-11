"""Disjoint mixed raw rectangles over the one frozen wide shape."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from time import perf_counter

from common import HERE,t,SHA,LO,HI,LANES,HB,MB,LB,N,DM,DL,P2
from common import hx,e_in,selectors,coord,exponent,expbox,val,sample,mixed,dump,archive


def curvature(l,left,right):
    if l.startswith("exp"):
        return min(val(l,left)[0],val(l,right)[0])
    d=val("sigmoid-",right)[0]
    D=val("sigmoid-",left)[1]
    assert 0<d<D<F(1,2)
    # g''(D)=-6+12D<0 over this interval: minimum at an endpoint.
    c=min(x*(1-x)*(1-2*x) for x in (d,D))
    return c*(2 if l=="tanh" else 1)


def band(l,q):
    a,b=map(exponent,val(l,q))
    assert a==b
    return a


def row(l,w):
    lo,hi=expbox(coord(w)),expbox(coord(w+N-1))
    pr=(band(l,lo),band(l,hi))
    info={"lane":l,"common_raw_base":hx(w),"input_exponent":e_in(w),"output_binades":pr}
    if pr[0]!=pr[1]:
        return info|{"seam":True}
    dx=P2(e_in(w)-23)
    force=curvature(l,lo,hi)*P2(23-pr[0])*(DM<<LB)*DL*dx*dx
    return info|{"seam":False,"true_mixed_lower_ulp":str(force),"ordinary_joint_floor_veto":force>3,
                 "even_with_arbitrary_extra_bit_veto":force>5}


def fixture(r,dm=DM,dl=DL):
    l=r["lane"]
    e=r["output_binades"][0]
    a=int(r["common_raw_base"],16)
    corners=[sample(l,a,i,j,ey=e) for i,j in ((0,0),(dm,0),(0,dl),(dm,dl))]
    k=mixed([y for _,y in corners])
    force=F(r["true_mixed_lower_ulp"])*F(dm*dl,DM*DL)
    assert force>5 and abs(k)>=4
    return {"lane":l,"base":hx(a),"output_binade":e,"inputs_outputs": [[hx(w),hx(y)] for w,y in corners],
            "digit_steps":[dm,dl],"signed_mixed_integer":k,"true_mixed_lower_ulp_for_these_steps":str(force),
            "least_integer_range_width_for_arbitrary_post_floor_carry":abs(k)//2}


def main():
    st=t.stamp();t0=perf_counter()
    rows=[row(l,w) for l in LANES for w in range(LO,HI,N)]
    by=defaultdict(Counter)
    by_e=defaultdict(Counter)
    assert len(rows)==640
    for r in rows:
        for b in (by[r["lane"]],by_e[r["input_exponent"]]):
            b["rows"]+=1
            b["seams"]+=r["seam"]
            b["veto"]+=r.get("ordinary_joint_floor_veto",False)
            b["veto_even_extra_bit"]+=r.get("even_with_arbitrary_extra_bit_veto",False)
    totals=sum(by.values(),Counter())
    totals["distinct_forced_failures_at_least_plain"]=totals["veto"]*(N//4)
    totals["distinct_forced_failures_at_least_extra_bit"]=totals["veto_even_extra_bit"]*(N//4)
    se={}
    for l in LANES:
        q=next((r for r in rows if r["lane"]==l and r.get("even_with_arbitrary_extra_bit_veto")),None)
        if q is not None:
            se[l]=fixture(q)
        else:
            # One longer rectangle, still intra-row and same upper mid bit.
            # It is not counted in the fixed disjoint packing below.
            q=next(r for r in rows if r["lane"]==l and not r["seam"]
                   and F(r["true_mixed_lower_ulp"])*F(255*1023,DM*DL)>5)
            se[l]=fixture(q,255,1023)
    wide_carry=fixture(next(r for r in rows if r["lane"]=="exp+" and r["common_raw_base"]=="40880000"),255,1023)
    assert wide_carry["least_integer_range_width_for_arbitrary_post_floor_carry"]>=256
    # The legitimate last carry need not leave integer mixed difference zero.
    inner=[F(0),F(3,5),F(3,5),F(6,5)]
    assert not mixed(inner) and mixed([p//1 for p in inner])==1
    put={"start":st,"sources_sha256":{n:SHA((HERE/n).read_bytes()) for n in ("common.py","screen.py")},
         "shape":{"domain_common_raw_half_open":[hx(LO),hx(HI)],"hi_mid_low":[HB,MB,LB],
                  "B_selector":"hi >> 3","C_selector":"hi & 1","A_rows_include_lane_and_input_exponent":True,
                  "A_entries":640,"B_entries":1024,"C_entries":2048,"entry_bytes":[4,2,1],
                  "literal_table_bytes_excluding_metadata_code_fallback":6656,
                  "nominal_remaining_bytes_in_8KiB":1536,
                  "proof_gifts":"unlimited tables, arbitrary real per-row fixed scale/phase, private B and C even "
                                "with raw affine main, or a bonus arbitrary per-word post-floor 0/1 bit"},
         "packing":{"raw_bit_positions_translated_as_xor":[LB+7,9],"rectangles_per_row":N//4,
                    "holds_fixed_high_mid_bit":True,"shape_words_including_seams":N*len(rows)},
         "by_lane":by,"by_e":by_e,"totals":totals,"finite_exact_RNE_witnesses_checked_analytically":se,
         "nontrivial_finite_carry_range_witness":wide_carry,
         "reference_ledger":archive("rectangle-rows.jsonl.gz",rows)}
    put["end"]=t.stamp()
    put["wall_seconds"]=perf_counter()-t0
    dump("screen.json",put)
    print(totals)
    print(dict(by))
    print({l:(r["base"],r["signed_mixed_integer"]) for l,r in se.items()})


if __name__=="__main__":
    main()
