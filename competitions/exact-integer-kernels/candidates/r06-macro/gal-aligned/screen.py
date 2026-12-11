"""Exhaust ALL candidate raw anchors in ONE shape; no runtime or oracle fitting."""
from collections import Counter,defaultdict
from decimal import Decimal,localcontext
from fractions import Fraction as F
from math import ceil,floor,isqrt
import struct
from time import perf_counter

from common import HERE,t,SHA,FIRST,END,B,P,N,H,A0,A1,NR,EA,EPS,Q,S,P2
from common import hx,raw_exp,mag,points,guess,rank_to_word,expect_rank,dump,archive


def box(v):
    """2^-96 outward enclosure of exp(-v); Decimal exp is correctly rounded."""
    with localcontext(prec=75):
        z=Decimal(-v.numerator)/Decimal(v.denominator)
        assert F(z)==-v
        y=z.exp()
        return floor(F(y.next_minus())*S),ceil(F(y.next_plus())*S)


def ceil_div(n,d):
    return -(-n//d)


def floors(n,m,a,b):
    """sum floor((a*i+b)/m) over 0<=i<n, via Euclidean reciprocity."""
    out=0
    while True:
        q,a=divmod(a,m)
        out+=q*n*(n-1)//2
        q,b=divmod(b,m)
        out+=q*n
        if a*n+b<m:
            return out
        n,b=divmod(a*n+b,m)
        m,a=a,m


def guard_count(e,m,j,k):
    # Round the product with a phase about the half integer. Near either edge
    # of the shifted residue period, the outward error crosses the midpoint.
    if not k:
        return 0
    mod=1<<(P-e)
    a=(-m)%mod
    b=(j*m+mod//2)%mod
    lo=k*(mod>>4)+1
    hi=mod-lo

    def lt(x):
        return N+floors(N,mod,a,b)-floors(N,mod,a,b+mod-x)
    return lt(hi+1)-lt(lo)


def union(intervals):
    out=[]
    for i,j in sorted(intervals):
        if out and i<=out[-1][1]+1:
            out[-1][1]=max(out[-1][1],j)
        else:
            out.append([i,j])
    return out


def wcount(quick):
    return sum(j-i+1 for i,j in quick)


def scan(base,steps):
    e=raw_exp(base)
    dx=P2(e-23)
    lo,hi=box(mag(base+N-1))
    left_lo,left_hi=box(mag(base))
    ey=lo.bit_length()-1-Q
    top=left_hi.bit_length()-1-Q
    assert lo.bit_length()==hi.bit_length() and left_lo.bit_length()==left_hi.bit_length()
    info={"base_raw":hx(base),"e":e,"output_binades":[ey,top]}
    if top!=ey:
        return info|{"ceiling_intervals":[],"packed":0,"seam":True}
    assert EA<=ey<=-1
    unit=1<<(Q+ey-23)
    grid=unit<<(23-P)
    tol=unit//16
    assert F(tol,unit)==EPS
    curv=F(lo,unit)*((H-1)*dx)**2
    a,b=box(mag(base+A0))
    sl,sh=steps[e]
    cands=[]
    before=0
    minlo=minhi=grid
    center=None
    for w in points(base):
        j=w-base
        m0=(a+grid//2)//grid
        m1=(b+grid//2)//grid
        assert m0==m1
        g=m0*grid
        v0,v1=a-g,b-g
        errlo=(v0 if v0>=0 else -v1 if v1<=0 else 0)
        errhi=max(abs(v0),abs(v1))
        minlo,minhi=min(minlo,errlo),min(minhi,errhi)
        assert errhi<=tol or errlo>tol
        close=errhi<=tol and 1<<P<=m0<1<<(P+1)
        packfit=m0*(j-(N-1))>=-(1<<31) and m0*j<(1<<31)
        if j==H:
            center={"err_bounds":list(map(str,(F(errlo,unit),F(errhi,unit)))),
                    "close":close,"usable":close and packfit}
        if close:
            before+=1
        if close and packfit:
            rho=max(j,N-1-j)*dx
            assert rho<1
            err=F(errhi,unit)
            target_lo,target_hi=F(a,unit),F(b,unit)
            # Y-P = (Y_anchor-G)*(1+u) + Y_anchor*(exp(u)-1-u).
            # exp(t) in [1-rho,1/(1-rho)] on the segment from 0 to u.
            all_err=err*(1+rho) + target_hi*rho*rho/(2*(1-rho))
            # Even an omniscient RNE guard cannot make RNE(P) correct on |Y-P|>1.
            r2=(1+err*(1+rho))/(target_lo*(1-rho)*dx*dx/2)
            radius=isqrt(floor(r2))
            guard=ceil(16*all_err)
            k=guard if 1<=guard<=7 else 0
            packed=m0|((j-A0)<<17)|((ey-EA)<<25)|(k<<29)
            cands.append({"j":j,"m":m0,"anchor_delta_ulp":list(map(str,(F(v0,unit),F(v1,unit)))),
                          "complete_row_abs_error_ulps_upper":str(all_err),
                          "necessary_radius_raw":radius,"packed":packed,
                          "full_radius_guard_16ths":k,"full_radius_certified_words":guard_count(e,m0,j,k)})
        a,b=a*sl//S,ceil_div(b*sh,S)
    chosen=min(cands,key=lambda r:(F(r["complete_row_abs_error_ulps_upper"]),abs(r["j"]-H),r["j"])) if cands else None
    quick=union((max(0,c["j"]-c["necessary_radius_raw"]),min(N-1,c["j"]+c["necessary_radius_raw"])) for c in cands)
    return info|{"seam":False,"curvature_three_point_lower_ulps":str(curv),
                 "all_affine_RNE_entire_row_impossible":curv>4,
                 "nearest_short_error_lower_upper_ulps":list(map(str,(F(minlo,unit),F(minhi,unit)))),
                 "aligned_anchors_before_i32_range":before,"center":center,"anchors":cands,
                 "chosen":chosen["j"] if chosen else None,"packed":chosen["packed"] if chosen else 0,
                 "full_radius_certified_words":chosen["full_radius_certified_words"] if chosen else 0,
                 "ceiling_intervals":quick}


def witness(row0,row1,missing):
    d=H-1
    assert row0["base_raw"]=="bf800000" and row0["output_binades"]==[-2,-2]
    row=int(row0["base_raw"],16)
    ey=row0["output_binades"][0]
    unit=1<<(Q+ey-23)
    x=[row+j for j in (0,d,2*d)]
    q=[box(mag(w)) for w in x]
    lw=q[0][0]-2*q[1][1]+q[2][0]
    hw=q[0][1]-2*q[1][0]+q[2][1]
    assert F(lw,unit)>4
    three={"raw":list(map(hx,x)),"exact_interval_second_difference_ulps":list(map(str,(F(lw,unit),F(hw,unit)))),
           "true_RNE":list(map(hx,(expect_rank(ey,p,unit) for p in q)))}
    row=int(row1["base_raw"],16)
    ey=row1["output_binades"][0]
    unit=1<<(Q+ey-23)
    j0=row1["chosen"]
    a=next(c for c in row1["anchors"] if c["j"]==j0)
    v=[]
    for j in (0,j0,N-1):
        w=row+j
        y=expect_rank(ey,box(mag(w)),unit)
        g=rank_to_word(ey,round(guess(ey,a["m"],j,j0,row1["e"])))
        v.append([hx(w),hx(y),hx(g)])
    assert v[1][1]==v[1][2] and all(z[1]!=z[2] for z in (v[0],v[2]))
    assert F(missing["nearest_short_error_lower_upper_ulps"][0])>EPS
    return {"any_affine_three_point_natural_row":three,
            "chosen_Gal_anchor_row_still_wrong_at_both_ends":{
                "base":row1["base_raw"],"center":row1["center"],"anchor":a,"rows_input_true_RNE_affine_RNE":v},
            "empty_neighbor_example":{"base":missing["base_raw"],"nearest_ulp":missing["nearest_short_error_lower_upper_ulps"]}}


def summarize(rows):
    by=defaultdict(Counter)
    for r in rows:
        z=by[r["e"]]
        z["rows"]+=1
        z["output_binade_seams"]+=r["seam"]
        if r["seam"]:
            continue
        ans=r["anchors"]
        z["geometric_center_usable"]+=r["center"]["usable"]
        z["Gal_aligned_rows_before_i32_range"]+=bool(r["aligned_anchors_before_i32_range"])
        z["Gal_aligned_rows_i32_valid"]+=bool(ans)
        z["Gal_aligned_anchors_i32_valid"]+=len(ans)
        z["aligned_anchors_rejected_by_signed_product_range"]+=r["aligned_anchors_before_i32_range"]-len(ans)
        z["all_affine_RNE_entire_row_impossible"]+=r["all_affine_RNE_entire_row_impossible"]
        z["Gal_optimistic_correct_word_ceiling"]+=wcount(r["ceiling_intervals"])
        z["certified_words_using_selected_pack_and_uniform_guard"]+=r["full_radius_certified_words"]
    totals=Counter()
    for z in by.values():
        for a,b in z.items():
            totals[a]+=b
    return dict(sorted(by.items())),totals


def main():
    start=t.stamp()
    tick=perf_counter()
    steps={e:box(P2(e-23)) for e in range(-5,3)}
    rows=[scan(w,steps) for w in range(FIRST,END,N)]
    per,all_=summarize(rows)
    assert len(rows)==NR==2048
    x=rows[(0xbf800000-FIRST)//N]
    y=next(r for r in rows if r["e"]==0 and r["packed"] and not r["center"]["usable"])
    z=next(r for r in rows if r["e"]==0 and not r["seam"] and F(r["nearest_short_error_lower_upper_ulps"][0])>EPS)
    wit=witness(x,y,z)
    tbl=struct.pack(f"<{NR}I",*(r["packed"] for r in rows))
    (HERE/"aligned-rows.u32le").write_bytes(tbl)
    report={"start":start,"end":t.stamp(),"wall_seconds":perf_counter()-tick,
            "sources_sha256":{f:SHA((HERE/f).read_bytes()) for f in ("common.py","screen.py")},
            "layout":{"negative_exp_raw_domain":[hx(FIRST),hx(END)],"raw_row_bits":B,"raw_words_per_row":N,
                      "align_offsets_relative_upper_middle":[A0-H,A1-H],"short_fraction_bits":P,
                      "allowed_anchor_error_native_ulp":str(EPS),"row_count":NR,"table_bytes":len(tbl),"table_sha256":SHA(tbl),
                      "row_word_fields_lsb_first":["m:17","signed_displacement_plus_128:8",
                                                   "output_exponent_plus_12:4","guard_16ths_or_0:3"],
                      "supplemental_guard_scope":"Guard is a uniform error ceiling quantized up to 1/16 ULP "
                          "for the selected alignment. Zero guard is not a committed path. The impossibility price "
                          "uses all individually potentially correct raw words with arbitrary check and free per-word anchor choice."},
            "geometrical_origin_rows_vs_Gal":all_,"by_input_exponent":per,
            "witnesses":wit,"rows":archive("row-ledger.jsonl.gz",rows),
            "scope":"Fixed shape only, 2^-96 outward interval arithmetic, no fixed-reference or dev input read, no candidate."}
    dump("screen.json",report)
    print(all_)
    print(wit)


if __name__=="__main__":
    main()
