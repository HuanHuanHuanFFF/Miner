"""One fixed raw grid, candidate-pair curvature veto and true raw cut alternative."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import floor,isqrt
import struct
from time import perf_counter

from common import HERE,t,SHA,FNS,LO,HI,N,L,SIGN,ORACLE_BASE,P2,FB
from common import hx,z,ex,br,rr,expbox,ds,outputs,odM,pair_result,encode,decode,boxexp,dump


def g(D):
    return D*(1-D)*(1-2*D)


def geometry():
    rows=[]
    counters=defaultdict(Counter)
    witnesses={}
    for w in range(LO,HI,N):
        p=ds(expbox(z(w)))
        q=ds(expbox(z(w+N-1)))
        D=ds(expbox(z(w+N//2)))
        coeff=tuple(x*(1-x) for x in D)
        A,P=map(encode,(D,coeff))
        tab=[A,P]
        for data,u in zip((D,coeff),tab):
            val,rad=decode(u)
            assert val-rad<=data[0]<=data[1]<=val+rad
        low,up=q[0],p[1]
        curv=min(g(low),g(up))  # g''(D)=-6+12D<0
        hi=up*(1-low)*(1-2*low)
        fct={}
        for f in FNS:
            counter=counters[f]
            R=list(map(lambda x:pair_result(outputs(x,f))[1],(p,q)))
            ey=[boxexp(outputs(a,f)) for a in (p,q)]
            same=ey[0]==ey[1]==(R[0]>>23)-127==(R[1]>>23)-127
            fct[f]={"seam":not same,"e_y_if_clean":ey[0] if same else None}
            counter["rows"]+=1
            counter["seams"]+=not same
            if not same:
                continue
            dt=((N-1)//2)*P2(ex(w)-23)
            v=(2 if f=="T" else 1)*curv*P2(23-ey[0])*dt*dt
            veto=v>5
            fct[f]["lower_true_second_difference_in_ULP"]=str(v)
            fct[f]["any_affine_raw_pair_fails_row"]=veto
            counter["even_affine_with_free_polarity_cannot_pair_all"]+=veto
            if veto and f not in witnesses:
                j=[w+i*((N-1)//2) for i in range(3)]
                R=[pair_result(outputs(ds(expbox(z(i))),f))[1] for i in j]
                d=R[0]-2*R[1]+R[2]
                assert abs(d)>=4
                witnesses[f]={"z_base":hx(w),"raw_words":list(map(lambda i:hx(rr(i,f)),j)),
                              "exact_RNE":list(map(hx,R)),"integer_second_difference":d}
        rows.append({"base_zword":hx(w),"packed_A_then_S":tab,"D_upper_for_entire_row":str(up),
                     "D_curvature_upper_for_entire_row":str(hi),"geometry_by_output":fct})
    assert len(rows)==512 and len(witnesses)==3
    return rows,counters,witnesses


def adaptive_cap():
    out={}
    for e in (1,2):
        curv=(L-F(1,4))*F(21,32)*P2(2*(e-23))
        d=isqrt(floor(5/curv))
        maxw=2+2*d
        out[e]={"curvature_min_ulp_per_raw_squared":str(curv),"max_integer_halfspan":d,
                "max_words_in_adaptive_affine_pair_row":maxw,"bound_min_literal_rows":(L+maxw-1)//maxw}
    total=sum(v["bound_min_literal_rows"] for v in out.values())
    return {"negative_sigmoid_only_e1_e2":out,"total_min_rows":total,"literal_4B_each_lower_bytes":4*total}


def exact_cut(M):
    assert 0<M<F(1,2)
    B=(1-M)/M
    h,f=LO,HI
    assert expbox(z(h))[1]<B<expbox(z(f))[0]
    while f-h>1:
        p=(h+f)//2
        l,r=expbox(z(p))
        if B<l:
            f=p
        else:
            assert r<B
            h=p
    return f


def raw_portal():
    controls=[]
    for f,L0 in (("D",0x3e7fffff),("S",pair_result(outputs(ds(expbox(F(1))),"S"))[0]),("T",0x3effffff)):
        M=(br(L0)+br(L0+1))/2
        d=odM(M,f)
        cut=exact_cut(d)
        test=[(hx(rr(i,f)),hx(pair_result(outputs(ds(expbox(z(i))),f))[1])) for i in (cut-1,cut)]
        each=[int(i[1],16) for i in test]
        assert ((each[0]>L0>=each[1]) if f=="D" else (each[1]>L0>=each[0]))
        controls.append({"output":f,"adjacent_raw":list(map(hx,(L0,L0+1))),"midpoint_in_D_coordinates":str(d),
                         "first_z_raw_beyond_exact_threshold":hx(cut),"input_RNE_neighbors":test,
                         "actual_RNE_in_given_pair_on_each_side":[i in (L0,L0+1) for i in each]})
    low,high=[pair_result(outputs(ds(expbox(z(w))),"S"))[1] for w in (0x3f800000,0x3fffffff)]
    assert low>>23==high>>23==126
    ranks=high-low+1
    states=(ranks+1)//2
    return {"raw_cut_controls":controls,
            "literal_one_pair_per_raw_cell_capacity":{
                "projection":"S","raw_domain":["3f800000","40000000"],"endpoints":list(map(hx,(low,high))),
                "all_intermediate_ranks_attained_by_step_bound":ranks,"min_fixed_adjacent_pairs":states,
                "one_bit_per_distinct_fixed_pair_lower_bytes":(states+7)//8,
                "scope":"For one fixed output pair per cell; procedure for generated pair/cut not assumed or ruled out."}}


def main():
    st=t.stamp();t0=perf_counter()
    rows,h,wit=geometry()
    tbl=struct.pack("<"+str(len(rows)*2)+"I",*(x for r in rows for x in r["packed_A_then_S"]))
    assert len(tbl)==4096
    (HERE/"states.u32le").write_bytes(tbl)
    out={"start":st,"sources_sha256":{f:SHA((HERE/f).read_bytes()) for f in ("common.py","screen.py")},
         "layout":{"region":["3d000000","41000000"],"row_bits":17,"row_count":512,
                   "anchor_and_derivative_Q_fraction_bits":FB,"table_bytes":len(tbl),"table_sha256":SHA(tbl),
                   "scope":"From raw row, two stored words A=D(z0) and S=A(1-A). Not a complete implementation."},
         "rows":rows,"geometry_summary":h,"finite_words_for_affine_pair_veto":wit,
         "any_adaptive_affine_pair_geometry":adaptive_cap(),"raw_cut_alternative":raw_portal()}
    out["end"]=t.stamp()
    out["wall_seconds"]=perf_counter()-t0
    dump("screen.json",out)
    print(dict(h))
    print(out["any_adaptive_affine_pair_geometry"])
    print(out["raw_cut_alternative"])


if __name__=="__main__":
    main()
