"""Fixed nine-layer mathematics, complete row-level test, and finite certificates."""
from collections import Counter,defaultdict
from decimal import Decimal,localcontext
from fractions import Fraction as F
from functools import lru_cache
import json
from time import perf_counter

from common import HERE,t,SHA,LO,HI,B,L,G,N,CELL,SIGN,BASE,EPS,P2
from common import hx,e_in,x_at,e_real,ib,add,sm,sub,mul,div,ab,lerp,touch,ri,text,word,phase_grid_dist,dump,archive


@lru_cache(None)
def exp_box(v):
    with localcontext(prec=82):
        z=Decimal(v.numerator)/Decimal(v.denominator)
        assert F(z)==v
        y=z.exp()
        return F(y.next_minus()),F(y.next_plus())


def normal_binade(a):
    x,y=map(e_real,a)
    assert x==y
    return x


def layer_bounds():
    rows={}
    # For every t, tau(t)+tau(2t)<=3/2, with one unpaired layer.
    pair_bound=F(L//2)*F(3,2)+(L&1)
    err_q=pair_bound*P2(-G-1)
    for e in range(-5,3):
        v=[]
        for k in range(L):
            # Max second derivative in the chosen output ULP chart is 2^24.
            d=P2(2*e+9-2*k)
            v.append({"layer":k,"raw_panel_words":N>>k,"surplus_abs_ulp_bound":str(d),
                      "nearest_coefficient_halfgrid_ulp":str(P2(-G-1)),
                      "bare_xor_drop_ulp_bound":str(d*F(2,N>>k)),
                      "half_raw_input_shift_ulp_bound":str(d*F(1,N>>k))})
        tail=P2(2*e+9-2*L)
        rows[e]={"layers":v,"unresolved_curvature_after_nine_ulp":str(tail),
                 "ideal_Q7_plus_curvature_total_ulp":str(tail+err_q)}
    assert F(rows[2]["ideal_Q7_plus_curvature_total_ulp"])==F(15,256)<EPS
    return {"paired_tent_sum_upper":str(pair_bound),"quantized_term_sum_abs_ulp_upper":str(err_q),"e":rows}


def wide():
    groups=defaultdict(Counter)
    rows=[]
    for sign in (0,SIGN):
        for w in range(LO,HI,N):
            w|=sign
            a,b=exp_box(x_at(w)),exp_box(x_at(w,N))
            ex=[normal_binade(v) for v in (a,b)]
            e=e_in(w)
            z=groups[f"{'-' if sign else '+'}{e:+d}"]
            z["rows"]+=1
            row={"base":hx(w),"e":e,"end_binades":ex}
            if ex[0]!=ex[1]:
                z["seam"]+=1
                rows.append(row|{"seam":True})
                continue
            # Surplus at leftmost and third quarter panels (scale 2).
            # alpha= -(1-B)^2/2 with B=exp(sigma*h/8), not a fit.
            u=exp_box(x_at(w,N//8)-x_at(w))
            p=exp_box(x_at(w,N//2)-x_at(w))
            v=sm(P2(23-ex[0]),a)
            dif=ab(sm(F(-1,2),mul(v,mul(mul(sub(ib(1),u),sub(ib(1),u)),sub(ib(1),p)))))
            assert not any(dif[0]<=q<dif[1] for q in (4*EPS,4))
            row|={"seam":False,"level2_surplus_spread_ulp":text(dif),
                  "stationary_full_RNE_veto":dif[0]>4,"stationary_forward_1p16_veto":dif[0]>4*EPS}
            for k,f in (("veto_any_uniform_RNE","stationary_full_RNE_veto"),
                        ("veto_forward_budget","stationary_forward_1p16_veto")):
                z[k]+=row[f]
            rows.append(row)
    assert len(rows)==1024
    totals=Counter()
    for y in groups.values():
        totals.update(y)
    return rows,groups,totals


def fixture(oracle=exp_box):
    @lru_cache(None)
    def y(j):
        return sm(P2(29),oracle(x_at(BASE,j)))

    def at(j):
        b,v=divmod(j,CELL)
        lin=lerp(y(0),y(N),F(j,N))
        t=y(j)
        fine=lerp(y(b*CELL),y((b+1)*CELL),F(v,CELL))
        return {"y":t,"linear":lin,"fine":fine,"truth_defect":sub(lin,t),
                "tail":sub(fine,t),"theta":div(sub(lin,fine),y(0))}

    return y,at


def terms(y,j,style):
    a=lerp(y(0),y(N),F(j,N))
    records=[]
    for k in range(L):
        m=N>>k
        q,v=divmod(j,m)
        l=q*m
        c= v>>(B-k-1)
        v2=(v^( (-c)&(m-1)))+(c if style!="xor_only" else 0)
        tau=F(2*v2,m)
        if not tau:
            continue
        d=sub(y(l+m//2),lerp(y(l),y(l+m),F(1,2)))
        dq=ib(ri(d)) if style=="integer_coeff" else d
        a=add(a,sm(tau,dq))
        records.append({"layer":k,"panel_start":l,"dyadic_tent":str(tau),"true_coefficient_ulp":text(d),
                        "used_coefficient_ulp":text(dq)})
    return a,records


def split(y,p,k,z):
    m=ri(sm(P2(p-23),y(0)))
    n=ri(sm(P2(k),z["theta"]))
    val=sub(z["linear"],ib(m*n*P2(23-p-k)))
    return m,n,val


def local():
    y,at=fixture()
    stat=[0,N//8,N//4,N//2,5*N//8,3*N//4]
    d1=sub(y(stat[1]),lerp(y(stat[0]),y(stat[2]),F(1,2)))
    d2=sub(y(stat[4]),lerp(y(stat[3]),y(stat[5]),F(1,2)))
    a=ab(sub(d1,d2))
    assert a[0]>4
    forks={"stationary_level2":{"two_panels_raw":list(map(lambda j:hx(BASE+j),stat)),
                                 "true_RNE":[word(y(j)) for j in stat],"surplus_contrast_ulp":text(a)}}
    for name,j,style in (("finite_tail_needs_RNE_guard",57,"exact"),
                         ("one_ULP_surplus_rounding_unsound_even_at_knot",256,"integer_coeff"),
                         ("bare_XOR_drops_needed_one",1148,"xor_only")):
        z=at(j)
        calc,trace=terms(y,j,style)
        gt=word(z["y"])
        ref=word(z["fine"])
        assert word(calc)!=gt
        assert (ref!=gt)==(style=="exact")
        if style=="exact":
            assert touch(calc,z["fine"]) and word(calc)==ref
        if style=="integer_coeff":
            assert j%CELL==0 and touch(z["fine"],z["y"])
        forks[name]={"input":hx(BASE+j),"j":j,"true":gt,"ideal_fold_RNE":ref,"bad":word(calc),
                     "bad_approx_minus_true_ulp":text(sub(calc,z["y"])),"layer_trace":trace}

    half=at(N//2)
    assert half["truth_defect"][0]>4097
    n1=at(1)["truth_defect"]
    assert F(14,100)<n1[0]<=n1[1]<F(15,100)
    n64=at(64)["truth_defect"]
    assert 9<n64[0]<=n64[1]<10
    d21={}
    for p in (15,16):
        v=at(21)
        m=ri(sm(P2(p-23),y(0)))
        d=phase_grid_dist(v["truth_defect"],m*P2(23-p-26))
        assert d[0]>EPS
        d21[p]={"m":m,"nearest_possible_product_error_ulp":text(d)}
    small=at(50935)
    a14=phase_grid_dist(y(0),F(512))
    near=phase_grid_dist(small["theta"],P2(-26))
    assert a14[0]>173 and small["theta"][0]>F(9,20000)
    assert 0<small["tail"][0]<=small["tail"][1]<F(1,256) and near[1]<P2(-32)
    assert 173*F(9,20000)-F(2,256)>EPS

    z=at(32501)
    m,n,val=split(y,15,27,z)
    assert m*n<1<<32 and ab(sub(val,z["y"]))[0]>EPS
    j=12
    c=at(j)
    mm,nn,q=split(y,15,27,c)
    assert mm==m and mm*nn<1<<32 and word(q)!=word(c["y"])
    theta=half["theta"]
    err_all=add(sm(128,theta),add(sm(P2(-28),y(0)),ib(128*P2(-28))))
    assert theta[0]*256>EPS and y(0)[0]*P2(-27)>EPS and err_all[0]>EPS
    forks["group_fold_single_u32_product"]={
        "gift_scope":"exact chord, exact relative folded correction, no cost of prefix/tail production",
        "A_in_Ulp":text(y(0)),"midpoint_true_defect_ulp":text(half["truth_defect"]),"q_at_most":19,
        "any_k_le_25":{"input":hx(BASE+1),"true_defect_ulp":text(n1),"minimum_product_grid_ulp":"1/4"},
        "any_full_width_m_ge_2p23":{"input":hx(BASE+64),"true_defect_ulp":text(n64),"minimum_product_grid_ulp":"16"},
        "p_le_14_k_ge_26":{"input":hx(BASE+50935),"theta":text(small["theta"]),"tail_ulp":text(small["tail"]),
                         "amplitude_nearest_Q14_distance_ulp":text(a14),"theta_distance_Q26":text(near)},
        "p15_or16_k26":{"input":hx(BASE+21),"distance":d21},
        "p15_k27_forward":{"input":hx(BASE+32501),"m":m,"n":n,"error_abs_ulp":text(ab(sub(val,z["y"])))},
        "p15_k27_finite_RNE":{"input":hx(BASE+j),"m":mm,"n":nn,"true":word(c["y"]),"bad":word(q),
                              "approx_minus_true_ulp":text(sub(q,c["y"]))},
        "half_grid_both_adverse_p15_k27_at_midpoint_ulp":text(err_all)}
    return forks


def main():
    st=t.stamp();t0=perf_counter()
    layers=layer_bounds()
    rows,by,total=wide()
    w=local()
    out={"start":st,"wall_seconds_before_archive":perf_counter()-t0,
         "sources_sha256":{n:SHA((HERE/n).read_bytes()) for n in ("common.py","screen.py")},
         "layout":{"magnitude_raw_interval":[hx(LO),hx(HI)],"both_signs":True,"row_bits":B,"layers":L,
                   "finest_raw_cell_step":CELL,"ideal_coefficient_guard_bits":G,
                   "probe_stage":"analytical exp test only; fixed same-width rows, true output binade seams rejected"},
         "wide_by_e_signed":by,"wide_totals":total,"halfgrid_and_tail":layers,"witnesses":w,
         "ledger":archive("wide-geometry.jsonl.gz",rows)}
    out["end"]=t.stamp()
    dump("screen.json",out)
    print(total)
    for key,x in w.items():
        print(key,{a:x[a] for a in ("input","true","bad") if a in x})


if __name__=="__main__":
    main()
