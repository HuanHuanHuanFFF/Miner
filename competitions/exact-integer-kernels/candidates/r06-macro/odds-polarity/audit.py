"""Independent positive-series envelopes, wrong-pair/sign witnesses, and budget replay."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
import gzip
import json
import math
import os
import platform
import struct
import sys
from time import perf_counter

from common import HERE,FWD,t,SHA,FNS,LO,HI,N,L,ORACLE_BASE,P2,FB
from common import hx,rr,z,ex,br,boxexp,ds,outputs,odM,pair_result,decode,fold,cubic_bound,dump
from census import census,Q,sign
from dev import test

P=1<<320


def up(a,b):
    return -(-a//b)


@lru_cache(None)
def exp(v):
    n,d=v.numerator,v.denominator
    assert 0<n<=8*d
    a=b=lo=hi=P
    for k in range(1,161):
        a=a*n//(k*d)
        b=up(b*n,k*d)
        lo+=a
        hi+=b
    hi+=up(b*n*162,161*(162*d-n))
    return F(lo,P),F(hi,P)


def for_census(v):
    a,b=exp(v)
    return math.floor(a*Q),math.ceil(b*Q)


def geometry(s):
    tab=(HERE/"states.u32le").read_bytes()
    assert len(tab)==s["layout"]["table_bytes"]==4096
    assert SHA(tab)==s["layout"]["table_sha256"]
    cnt={f:Counter() for f in FNS}
    for k,(a,p) in enumerate(struct.iter_unpack("<2I",tab)):
        r=s["rows"][k]
        w0=LO+k*N
        w1=w0+N-1
        w=w0+N//2
        assert r["base_zword"]==hx(w0) and r["packed_A_then_S"]==[a,p]
        b=ds(exp(z(w)))
        c=tuple(v-v*v for v in b)
        for y,wrd in ((b,a),(c,p)):
            x,rad=decode(wrd)
            assert x-rad<=y[0]<=y[1]<=x+rad
        av,bv=map(lambda i:ds(exp(z(i))),(w0,w1))
        l,u=bv[0],av[1]
        assert u<=F(r["D_upper_for_entire_row"])
        assert u*(1-l)*(1-2*l)<=F(r["D_curvature_upper_for_entire_row"])
        g=min(v-3*v**2+2*v**3 for v in (l,u))
        for f,o in r["geometry_by_output"].items():
            out=[outputs(v,f) for v in (av,bv)]
            es=[boxexp(v) for v in out]
            ws=[pair_result(v)[1] for v in out]
            same=es[0]==es[1]==(ws[0]>>23)-127==(ws[1]>>23)-127
            assert same!=o["seam"]
            cnt[f]["rows"]+=1
            cnt[f]["seams"]+=o["seam"]
            if same:
                eo=es[0]
                assert eo==o["e_y_if_clean"]
                step=P2(ex(w0)-23)*((N-1)//2)
                b0=g*step*step*P2(23-eo)*(2 if f=="T" else 1)
                assert (b0>5)==o["any_affine_raw_pair_fails_row"]
                cnt[f]["even_affine_with_free_polarity_cannot_pair_all"]+=b0>5
    assert cnt==s["geometry_summary"]
    for f,r in s["finite_words_for_affine_pair_veto"].items():
        w=int(r["z_base"],16)
        p=[w+j*((N-1)//2) for j in range(3)]
        assert [hx(rr(v,f)) for v in p]==r["raw_words"]
        y=[pair_result(outputs(ds(exp(z(v))),f))[1] for v in p]
        assert list(map(hx,y))==r["exact_RNE"]
        assert y[0]-2*y[1]+y[2]==r["integer_second_difference"]
    assert exp(F(2))[0]>7
    cap=s["any_adaptive_affine_pair_geometry"]
    tot=0
    for e,q in cap["negative_sigmoid_only_e1_e2"].items():
        x=F(21,32)*(L-F(1,4))*P2(2*(int(e)-23))
        j=q["max_integer_halfspan"]
        assert x*j*j<=5<x*(j+1)**2
        assert q["max_words_in_adaptive_affine_pair_row"]==2+2*j
        assert q["bound_min_literal_rows"]==up(L,2+2*j)
        tot+=q["bound_min_literal_rows"]
    assert tot==cap["total_min_rows"] and 4*tot==cap["literal_4B_each_lower_bytes"]>8192
    return cnt


def raw_cut(s):
    a=s["raw_cut_alternative"]
    sides=[]
    for q in a["raw_cut_controls"]:
        f=q["output"]
        v=int(q["first_z_raw_beyond_exact_threshold"],16)
        b,c=map(lambda y:int(y,16),q["adjacent_raw"])
        m=odM((br(b)+br(c))/2,f)
        assert m==F(q["midpoint_in_D_coordinates"]) and c==b+1
        M=(1-m)/m
        assert exp(z(v-1))[1]<M<exp(z(v))[0]
        ss=[(hx(rr(w,f)),hx(pair_result(outputs(ds(exp(z(w))),f))[1])) for w in (v-1,v)]
        assert list(map(list,ss))==q["input_RNE_neighbors"]
        mark=[int(y,16) in (b,c) for x,y in ss]
        assert mark==q["actual_RNE_in_given_pair_on_each_side"]
        sides.append(mark)
    assert any(not all(x) for x in sides)
    v=a["literal_one_pair_per_raw_cell_capacity"]
    zz=[pair_result(outputs(ds(exp(z(w))),"S"))[1] for w in (0x3f800000,0x3fffffff)]
    assert list(map(hx,zz))==v["endpoints"]
    n=(zz[1]-zz[0]+1)
    assert n==v["all_intermediate_ranks_attained_by_step_bound"]
    assert up(n,2)==v["min_fixed_adjacent_pairs"] and up(up(n,2),8)==v["one_bit_per_distinct_fixed_pair_lower_bytes"]
    return sides


def errors(s,s1):
    gain,nb,_=census(s,for_census,keep_examples=False)
    assert gain==s1["counts"] and nb==s1["max_abs_determinant_numerator_bits_after_removing_common_power_of_two_per_sample"]
    row=s["rows"][(ORACLE_BASE-LO)//N]
    a,q=decode(row["packed_A_then_S"][0])
    e=exp(z(ORACLE_BASE+N//2))
    d=ds(e)
    total=0
    for tag,o in s1["finite_examples"].items():
        f,mode=tag.split(":")
        zword=int(o["zword"],16)
        zr=z(zword)
        el,eh=exp(zr)
        rad=(zr-z(ORACLE_BASE+N//2))/2
        lower,want=pair_result(outputs(ds((el,eh)),f))
        assert hx(rr(zword,f))==o["function_input"]
        assert hx(lower)==o["lo_word"] and hx(want)==o["correct"]
        sig=1 if ((want==lower+1)==(f=="D")) else -1
        m=odM((br(lower)+br(lower+1))/2,f)
        H=fold(a,m,rad)
        assert H/q*P2(31+22)==o["quantized_anchor_linear_cayley_num"]
        if mode=="cubic_alone":
            assert all(sign(fold(y,m,rad))==-sig for y in d)
        elif mode=="quantization_alone":
            clo=a*(1-m)*e[0]-(1-a)*m*eh
            chi=a*(1-m)*e[1]-(1-a)*m*el
            assert sign(clo)==sign(chi)==-sig
        else:
            assert mode=="low32_alias" and abs(H)>cubic_bound(a,q,m,rad) and sign(H)==sig
            x=o["quantized_anchor_linear_cayley_num"]
            assert sign(((x+(1<<31))&0xffffffff)-(1<<31))==-sig
        total+=1
    return N*3,total


def dev_check(s,d):
    g=(HERE/"dev-trace.jsonl.gz").read_bytes()
    v=d["trace_binding"]
    assert SHA(g)==v["gzip_sha256"]
    p=gzip.decompress(g)
    assert SHA(p)==v["raw_sha256"]
    book={}
    for line in p.splitlines():
        r=json.loads(line)
        w=int(r["raw_input"],16);f=r["function"]
        assert (f,w) not in book
        assert test(s["rows"],w,f,exp)==r
        book[f,w]=r
    assert len(book)==v["rows"]
    old=t.history()
    r=(HERE.parent/"footprint-budget/result.json").read_bytes()
    x=d["conditional_budget"]
    assert SHA(r)==x["footprint_receipt_sha256"]
    sz=json.loads(r)["base_total_linked_bytes"]
    fac=math.prod((65536+8192)/(65536+b) for b in sz.values())**.25
    flags=("oracle_pair_with_certified_polarity","raw_pair_and_polarity_both_certified")
    tags=("with_true_pair_certified_polarity",flags[1])
    real={}
    for flag,tag in zip(flags,tags):
        for paid in (False,True):
            vals=[]
            for (arch,fn),hist in old.items():
                tmp=[]
                for raw,(_,cost) in hist.items():
                    row=book.get((fn,raw))
                    if row is None:y=cost+2
                    elif row[tag]:y=25
                    else:y=cost+(25 if paid else 0)
                    tmp.append((t.weight(raw),cost,y))
                for i,j in enumerate((.55,.30,.05)):
                    p=math.fsum(v[i]*x for v,x,_ in tmp)
                    q=math.fsum(v[i]*y for v,_,y in tmp)
                    vals.append((q/p)**(j/6))
            k="paid_inside_misses" if paid else "free_inside_miss_transfer"
            real[flag+":"+k]=p=fac*math.prod(vals)
            assert abs(p-x["ratios"][flag][k]["ratio_at_25"])<1e-12
    return len(book),real


def main():
    st=t.stamp();t0=perf_counter()
    ds0={}
    for n in ("screen","census","dev"):
        p=(HERE/(n+".json")).read_bytes()
        ds0[n]=(SHA(p),json.loads(p))
    (a,s),(b,c),(d,e)=ds0.values()
    assert c["screen_sha256"]==e["screen_sha256"]==a
    for n,k in s["sources_sha256"].items():
        assert SHA((HERE/n).read_bytes())==k
    assert SHA((HERE/"census.py").read_bytes())==c["source_sha256"]
    assert SHA((HERE/"dev.py").read_bytes())==e["driver_sha256"]
    ff=geometry(s)
    rr=raw_cut(s)
    n,ex0=errors(s,c)
    q,rs=dev_check(s,e)
    old={}
    for n0 in ("cross-midpoint","output-anchor","radix-mobius"):
        old[n0]=SHA((HERE.parent/n0/"README.md").read_bytes())
    o={"start":st,"end":t.stamp(),"wall_seconds":perf_counter()-t0,
       "driver_sha256":SHA((HERE/"audit.py").read_bytes()),"helper_sha256":SHA(FWD.read_bytes()),
       "source_receipts_sha256":{"screen.json":a,"census.json":b,"dev.json":d},"prior_contract_docs":old,
       "row_geometry_replayed":ff,"raw_cut_pairs_remain_anchored":[list(v) for v in rr],
       "positive_series_independent_polarity_calls":n,"fraction_rechecked_finite_examples":ex0,
       "independent_dev_words":q,"conditional_budget_replay_at_25":rs,
       "environment":{"platform":platform.platform(),"cpu":os.getenv("PROCESSOR_IDENTIFIER"),"python":sys.version},
       "scope":"Independent positive-series source and rational witness arithmetic. Verify model output, "
               "not target C/ISA, exact-c fallback, or official inputs."}
    dump("audit.json",o)
    print(n,ex0,q,rs)


if __name__=="__main__":
    main()
