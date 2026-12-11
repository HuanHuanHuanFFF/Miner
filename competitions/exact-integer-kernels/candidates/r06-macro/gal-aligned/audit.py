"""Recheck all classifications using an independent positive-series enclosure."""
from collections import Counter
from contextlib import ExitStack
from fractions import Fraction as F
import gzip
import json
import math
import os
from pathlib import Path
import platform
import struct
import subprocess as sp
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

from common import HERE,FWD,t,SHA,FIRST,END,N,H,A0,A1,EA,P,P2,EPS,NR
from common import hx,mag,load,dump,rank_to_word
from cost import dev_grid,weight

AQ=128
S=1<<AQ


def up(n,d):
    return (n+d-1)//d


def exp_inverse(z):
    # Bound exp(+z) using integer-directed term recurrence, then reciprocate.
    n,d=z.numerator,z.denominator
    assert 0<n<=8*d
    pl=ph=lo=hi=S
    for k in range(1,97):
        pl=pl*n//(k*d)
        ph=up(ph*n,k*d)
        lo+=pl
        hi+=ph
    hi+=up(ph*n*98,97*(98*d-n))
    return S*S//hi,up(S*S,lo)


def fixed_window(lo,hi,grid,tol):
    # Determine all possible and all certain grid points in the epsilon
    # band, without using nearest-integer rounding in the main generator.
    def area(l,r):
        l=max(l,1<<P)
        r=min(r,(1<<(P+1))-1)
        return list(range(l,r+1))
    possible=area(up(lo-tol,grid),(hi+tol)//grid)
    certain=area(up(hi-tol,grid),(lo+tol)//grid)
    assert possible==certain and len(certain)<=1
    return certain


def interval_events(q):
    events=Counter()
    for p,r in q:
        events[p]+=1
        events[r+1]-=1
    out=[]
    opened=0
    for p,d in sorted(events.items()):
        if not opened and d:
            start=p
        opened+=d
        if not opened and d:
            out.append([start,p-1])
        assert opened>=0
    assert not opened
    return out


def verify_all(rows,table):
    out=Counter()
    steps={e:exp_inverse(P2(e-23)) for e in range(-5,3)}
    for i,(row,tag) in enumerate(zip(rows,struct.iter_unpack("<I",table))):
        base=FIRST+i*N
        e=((base>>23)&255)-127
        assert row["base_raw"]==hx(base) and row["e"]==e and row["packed"]==tag[0]
        ends=[exp_inverse(mag(j)) for j in (base+N-1,base)]
        es=[lo.bit_length()-1-AQ for lo,_ in ends]
        assert es==[hi.bit_length()-1-AQ for _,hi in ends]==row["output_binades"]
        ey=es[0]
        if es[0]!=es[1]:
            assert row["seam"] and not tag[0]
            out["seam_rows"]+=1
            continue
        assert not row["seam"]
        u=1<<(AQ+ey-23)
        d=P2(e-23)
        cv=F(ends[0][0],u)*((H-1)*d)**2
        stored=F(row["curvature_three_point_lower_ulps"])
        assert stored<=cv and (cv>4)==row["all_affine_RNE_entire_row_impossible"]
        out["any_affine_RNE_full_row_veto"]+=cv>4
        p,q=exp_inverse(mag(base+A0))
        st=steps[e]
        lims=[]
        good={}
        before=0
        for j in range(A0,A1+1):
            m=fixed_window(p,q,u<<(23-P),u//16)
            before+=bool(m)
            fit=m and -(1<<31)<=m[0]*(j-N+1)<=m[0]*j<(1<<31)
            if j==H:
                assert bool(fit)==row["center"]["usable"] and bool(m)==row["center"]["close"]
                out["usable_unmoved_centers"]+=bool(fit)
            if fit:
                good[j]=(m[0],F(p,u),F(q,u))
            p,q=p*st[0]//S,up(q*st[1],S)
            out["raw_anchor_positions_rechecked"]+=1
        assert before==row["aligned_anchors_before_i32_range"]
        assert list(good)==[a["j"] for a in row["anchors"]]
        out["usable_Gal_rows"]+=bool(good)
        out["usable_Gal_anchors"]+=len(good)
        for a in row["anchors"]:
            j=a["j"]
            m,L,U=good[j]
            assert m==a["m"]
            A=F(m<<(23-P))
            a0,a1=map(F,a["anchor_delta_ulp"])
            assert -EPS<=a0<=L-A<=U-A<=a1<=EPS
            delta=max(abs(L-A),abs(U-A))
            rho=d*max(j,N-1-j)
            E=F(a["complete_row_abs_error_ulps_upper"])
            assert delta*(1+rho)+U*rho*rho/(2*(1-rho))<=E
            R=a["necessary_radius_raw"]
            assert L*(1-rho)*(d*(R+1))**2/2-delta*(1+rho)>1
            lims.append((max(j-R,0),min(j+R,N-1)))
            k=a["full_radius_guard_16ths"]
            assert k==(math.ceil(16*E) if E<=F(7,16) else 0)
            assert a["packed"]==(k<<29)|((ey-EA)<<25)|((j-A0)<<17)|m
            C=0
            if k:
                # Brute periodic test, independent of Euclidean floor-sum.
                D=1<<(P-e)
                lo=k*(D//16)
                C=sum(lo<((m*(j-i)+D//2)&(D-1))<D-lo for i in range(N))
            assert C==a["full_radius_certified_words"]
        cc=interval_events(lims)
        assert cc==row["ceiling_intervals"]
        out["upper_possible_words"]+=sum(b-a+1 for a,b in cc)
        if good:
            v=min(row["anchors"],key=lambda a:(F(a["complete_row_abs_error_ulps_upper"]),abs(a["j"]-H),a["j"]))
            assert v["j"]==row["chosen"] and v["packed"]==row["packed"]
            assert v["full_radius_certified_words"]==row["full_radius_certified_words"]
            out["certified_uniform_guard_words"]+=v["full_radius_certified_words"]
        else:
            assert not any((row["packed"],row["full_radius_certified_words"],row["chosen"] is not None))
    return out


def witness_reference(p,rows):
    w=p["witnesses"]
    three=w["any_affine_three_point_natural_row"]
    q=[exp_inverse(mag(int(x,16))) for x in three["raw"]]
    unit=1<<(AQ-2-23)
    L=q[0][0]-2*q[1][1]+q[2][0]
    U=q[0][1]-2*q[1][0]+q[2][1]
    a,b=map(F,three["exact_interval_second_difference_ulps"])
    assert 4<a<=F(L,unit)<=F(U,unit)<=b
    words=dict(zip(three["raw"],three["true_RNE"]))
    row=w["chosen_Gal_anchor_row_still_wrong_at_both_ends"]
    base=int(row["base"],16)
    m,j=(row["anchor"][k] for k in ("m","j"))
    mod=1<<(P-(((base>>23)&255)-127))
    pred_diffs=[]
    for z,y,pred in row["rows_input_true_RNE_affine_RNE"]:
        assert z not in words or y==words[z]
        words[z]=y
        l,h=exp_inverse(mag(int(z,16)))
        e=l.bit_length()-1-AQ
        s=1<<(AQ+e-23)
        assert rank_to_word(e,round(F(l,s)))==int(y,16)==rank_to_word(e,round(F(h,s)))
        ip,res=divmod(m*(base+j-int(z,16)),mod)
        near=ip+(2*res>mod or (2*res==mod and ip&1))
        assert rank_to_word(e,(m<<(23-P))+near)==int(pred,16)
        pred_diffs.append(int(y,16)-int(pred,16))
    assert pred_diffs==[24,0,24]
    w0=w["empty_neighbor_example"]
    L,U=map(F,w0["nearest_ulp"])
    b0=int(w0["base"],16)
    ii=(b0-FIRST)//N
    ey=rows[ii]["output_binades"][0]
    unit=1<<(AQ+ey-23)
    gap=unit<<(23-P)
    d_l=d_h=gap
    for j in range(A0,A1+1):
        x,y=exp_inverse(mag(b0+j))
        near=(x+gap//2)//gap
        assert near==(y+gap//2)//gap
        t0,t1=x-near*gap,y-near*gap
        d_l=min(d_l,max(0,t0,-t1))
        d_h=min(d_h,max(abs(t0),abs(t1)))
    assert EPS<L<=F(d_l,unit)<=F(d_h,unit)<=U and not rows[ii]["anchors"]
    for f in ("template.c","eik.h"):
        assert SHA((t.RUNTIME/f).read_bytes())==t.HASH[f]
    with TemporaryDirectory(prefix=".gal-oracle-",dir=HERE) as td,ExitStack() as closer:
        e=t.compile_dll(Path(td),t.RUNTIME/"template.c","exact")
        closer.callback(t.release,e)
        fun=t.unary(e,"eik_exp")
        assert all(hx(fun(int(z,16)))==y for z,y in words.items())
    return {"unique_natural_witness_words_rechecked_by_fixed_host_exact_c":len(words),
            "words":words,"shifted_row_true_minus_affine_RNE_raw":pred_diffs,
            "empty_row_all_positions_rechecked_directly":A1-A0+1,
            "fixed_exact_c_sha256":t.HASH["template.c"],"fixed_header_sha256":t.HASH["eik.h"]}


def budget(cost,rows,table):
    old,stamp=dev_grid()
    assert stamp==cost["development_provenance"]
    p=(HERE.parent/"footprint-budget/result.json").read_bytes()
    assert SHA(p)==cost["size_model_sha256"]
    sizes=json.loads(p)["base_total_linked_bytes"]
    gz=(HERE/"development-ceiling.jsonl.gz").read_bytes()
    trace=cost["oracle_upper_candidate_trace"]
    assert SHA(gz)==trace["gzip_sha256"]
    raw=gzip.decompress(gz)
    assert SHA(raw)==trace["raw_sha256"]
    seq=[json.loads(l) for l in raw.splitlines()]
    seen=set()
    groups={a:[[],[],[]] for a in old}
    for ar,w,y,n,claimed,guard,good,_,pred in seq:
        x=int(w,16)
        assert (int(y,16),n)==old[ar][x] and (ar,x) not in seen
        seen.add((ar,x))
        cover=False
        if FIRST<=x<END:
            j,l=divmod(x-FIRST,N)
            cover=any(a<=l<=b for a,b in rows[j]["ceiling_intervals"])
        assert cover==claimed and good==(y==pred) and (not guard or good)
        for k,m in enumerate(weight(x)):
            groups[ar][k].append((m*n,m*n*(not cover)))
    assert len(seen)==trace["rows"]==sum(map(len,old.values()))
    terms=[]
    for a in old:
        for p,us in zip((.55,.30,.05),groups[a]):
            x,y=map(math.fsum,zip(*us))
            terms.append((y/x)**(p/6))
    inst=math.prod(terms)
    D=len(table)
    beta=math.prod((D+65536)/(v+65536) for v in sizes.values())**.25
    score=inst*beta
    assert .90<score
    assert abs(score-cost["proxy_by_total_link_bytes_each_target"][str(D)]["zero_cost_per_word_choose_any_aligned_anchor"])<1e-13
    no_size=inst*math.prod(65536/(v+65536) for v in sizes.values())**.25
    return {"bound_recomputed":score,"trace_rows_replayed":len(seen),
            "maximum_common_linked_bytes_at_point90_even_when_hits_free":65536*((.90/no_size)**2-1)}


def main():
    st=t.stamp();t0=perf_counter()
    r,rows,tbl,ds=load()
    c=(HERE/"cost.json").read_bytes();d=json.loads(c)
    assert d["screen_sha256"]==ds and d["helper_sha256"]==SHA(FWD.read_bytes())
    assert SHA((HERE/"cost.py").read_bytes())==d["driver_sha256"]
    counts=verify_all(rows,tbl)
    for k,z in (("usable_unmoved_centers","geometric_center_usable"),("usable_Gal_rows","Gal_aligned_rows_i32_valid"),
                ("usable_Gal_anchors","Gal_aligned_anchors_i32_valid"),("seam_rows","output_binade_seams"),
                ("any_affine_RNE_full_row_veto","all_affine_RNE_entire_row_impossible"),
                ("upper_possible_words","Gal_optimistic_correct_word_ceiling"),
                ("certified_uniform_guard_words","certified_words_using_selected_pack_and_uniform_guard")):
        assert counts[k]==r["geometrical_origin_rows_vs_Gal"][z]
    assert counts["raw_anchor_positions_rechecked"]==(NR-counts["seam_rows"])*(A1-A0+1)
    proof=witness_reference(r,rows)
    costs=budget(d,rows,tbl)
    out={"start":st,"end":t.stamp(),"wall_seconds":perf_counter()-t0,
         "driver_sha256":SHA((HERE/"audit.py").read_bytes()),"screen_sha256":ds,
         "cost_sha256":SHA(c),"geometry":counts,"finite_witnesses":proof,"accounting":costs,
         "environment":{"platform":platform.platform(),"cpu":os.getenv("PROCESSOR_IDENTIFIER"),
                        "python":sys.version,"gcc":sp.check_output([os.getenv("CC","gcc"),"--version"],text=True).splitlines()[0]},
         "scope":"Independent positive rational series and integer interval checks, literal guard enumeration, "
                 "fixed exact-c WITNESSES ONLY. No candidate or ISA/official experiment."}
    dump("audit.json",out)
    print(json.dumps(out,indent=2))


if __name__=="__main__":
    main()
