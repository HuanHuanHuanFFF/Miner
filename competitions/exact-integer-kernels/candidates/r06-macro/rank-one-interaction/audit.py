"""Independent positive-series minors and inverse recurrence for the low codes."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
import gzip
import hashlib
import json
import math
import os
import platform
import struct
import sys
from time import perf_counter

from common import HERE,FWD,t,SHA,LO,HI,M,L,W,LANES,X,U,H,SIGN,P2
from common import hx,raw,x,e_real,ri,unpack,dump

Q=1<<320


def ceil_div(n,d):
    return -(-n//d)


@lru_cache(None)
def positive(z):
    n,d=z.numerator,z.denominator
    assert 0<n<=8*d
    a=b=v=w=Q
    for k in range(1,161):
        a=a*n//(k*d)
        b=ceil_div(b*n,k*d)
        v+=a
        w+=b
    return v,w+ceil_div(b*n*162,161*(162*d-n))


def out(f,z):
    i,j=positive(z)
    Y=F(i,Q),F(j,Q)
    if f=="exp+":
        return Y
    if f=="exp-":
        return F(Q,j),F(Q,i)
    if f=="sigmoid+":
        return tuple(v/(1+v) for v in Y)
    if f=="sigmoid-":
        return tuple(1/(1+v) for v in Y[::-1])
    assert f=="tanh"
    return tuple((v-1)/(v+1) for v in Y)


def mixed(c):
    return sum(v*s for v,s in zip(c,(1,-1,-1,1)))


def prod(a,b):
    p=[u*v for u,v in product(a,b)]
    return min(p),max(p)


def disjoint(a,b):
    return a[1]<b[0] or b[1]<a[0]


def check_minors(s):
    r=unpack("minor-rows.jsonl.gz",s["ledger"])
    assert len(r)==320
    pos=Counter()
    words=0
    for f,w in product(LANES,range(LO,HI,W)):
        a=r.pop(0)
        assert (a["projection"],a["common_base"])==(f,hx(w))
        v=[out(f,x(w+j)) for j in (0,W-1)]
        ex=[e_real(z[0]) for z in v]
        assert [e_real(z[1]) for z in v]==ex
        rs=[((e+126)<<23)+ri(tuple(f*P2(23-e) for f in h)) for e,h in zip(ex,v)]
        use=ex[0]==ex[1]==(rs[0]>>23)-127==(rs[1]>>23)-127
        assert use!=a["seam"]
        if not use:
            continue
        e=a["e_y"]
        assert ex==[e,e]
        for kind,(rm,rl) in s["rectangle_choices"].items():
            B=[];N=[];R=[]
            for (m0,m1),(l0,l1) in product(rm,rl):
                z=[w+m*L+l for m,l in ((m0,l0),(m1,l0),(m0,l1),(m1,l1))]
                y=[tuple(c*P2(23-e) for c in out(f,x(i))) for i in z]
                lows=[p[0] for p in y];highs=[p[1] for p in y]
                v=mixed(lows);hi=mixed(highs)
                # The middle terms have negative signs: replace by the other ends.
                d=(highs[1]-lows[1])+(highs[2]-lows[2])
                B.append((v-d,hi+d))
                ss=list(map(ri,y)); N.append(mixed(ss))
                R.append([[hx(raw(f,i)),hx(((126+e)<<23)+u)] for i,u in zip(z,ss)])
                words+=4
            q=a["minors"][kind]
            assert N==q["integer_mixed"]
            if "witness_corners" in q:
                assert R==[p["raw_input_true_RNE"] for p in q["witness_corners"]]
            ys=[(d-2,d+2) for d in N]
            xs=[(l-F(1,4),h+F(1,4)) for l,h in B]
            signs=[disjoint(prod(p[0],p[3]),prod(p[1],p[2])) for p in (ys,xs)]
            assert signs==[q["RNE_veto"],q["forward_1p16_veto"]]
            for b,k in zip(signs,("strict_RNE_veto","strict_forward_veto")):
                pos[f,k]+=b
            if kind=="disjoint" and not f.startswith("exp"):
                assert prod(B[0],B[3])[1]<prod(B[1],B[2])[0]
                pos[f,"not_real_rank_one_on_disjoint_minor"]+=1
    assert not r
    for f,n in s["by_projection"].items():
        assert pos[f,"strict_RNE_veto"]==n["RNE_failed_minors"]
        assert pos[f,"strict_forward_veto"]==n["forward_failed_minors"]
    return {f:{k:v for (g,k),v in pos.items() if g==f} for f in LANES},words


def natural_row(s):
    p=list(positive(F(5)))
    q=list(positive(F(87,16))) # 5+7/16
    step=positive(H)
    prior=None
    run=[0,0];cnt=[0,0];max_run=0
    hist=Counter();h=hashlib.sha256()
    for l in range(L):
        r=[]
        for lo,hi in (p,q):
            j=(2*U*Q+lo)//(2*lo)
            assert j==(2*U*Q+hi)//(2*hi) and (1<<23)<=j<(1<<24)
            r.append(j)
        d=r[0]-r[1]
        if prior is None:
            run=[1,1]
        else:
            k=prior-d
            assert k>=1
            hist[k]+=1
            for i in (0,1):
                if k<=i+1:
                    run[i]+=1
                else:
                    cnt[i]+=(run[i]+1)//2
                    if i==0:
                        max_run=max(run[i],max_run)
                    run[i]=1
        prior=d
        h.update(struct.pack("<I",d))
        p,q=[(lo*step[0]//Q,ceil_div(hi*step[1],Q)) for lo,hi in (p,q)]
    for i in (0,1):
        cnt[i]+=(run[i]+1)//2
    max_run=max(run[0],max_run)
    assert cnt==[s["distinct_required_V_at_least"],s["distinct_required_V_even_for_closed_half_cells"]]
    assert dict(hist)=={int(k):n for k,n in s["successive_rank_difference_drop_hist"].items()}
    assert h.hexdigest()==s["rank_difference_stream_sha256_only"]
    return *cnt,max_run


def true_ulp(m,l):
    v=out("exp-",F(5)+F(m,16)+l*H)
    return U*v[0],U*v[1]


def state(s):
    p=s["low_projection_census"]
    low,lclosed,mx=natural_row(p)
    z=s["single_low_product"]
    j=z["same_state"]
    a=[true_ulp(q,0) for q in range(M)]
    v=[ri(u) for u in a]
    w=[ri(true_ulp(q,L-1)) for q in range(M)]
    assert v==z["raw_anchors_l0_RNE"] and w==z["raw_anchors_last_low_RNE"]
    ds=[v[0]-w[0]-(x-y) for x,y in zip(v,w)]
    assert ds==z["terminal_mixed_integer_values"]
    K=ds[-1]
    Qmax=z["unwrapped_product_fraction_bits_at_most"]
    assert (K-2)*(1<<Qmax)<=1<<33<(K-2)*(1<<(Qmax+1))
    assert (K+2)*(1<<Qmax)//(low-1)==z["U_span_cap_from_V_codes_and_that_product"]
    l,h=a[0][0]-a[-1][1],a[0][1]-a[-1][0]
    assert (l-1)/64-2>z["U_span_cap_from_V_codes_and_that_product"]
    assert (h+1)/512+2<j["drops_s_ge_9_U_span_cap"]+1
    check=[]
    cap=j["drops_s_ge_9_U_span_cap"]
    vals=set(range(1,1+cap))
    for d in ds[1:-1]:
        # Carve exactly the set of integer numerators for a closed ratio box.
        vals={D for D in vals if ((d+2)*D)//K >= ceil_div((d-2)*D,K)}
        check.append(len(vals))
    assert not vals
    stop=j["difference_vectors_passing_only_endpoint_necessary_test"]
    for shift in (7,8):
        boxes=j["pools_s7_s8"][str(shift)]["integer_box_per_U_from_A_rank"]
        for v,(lo,hi) in zip(a,boxes):
            assert lo<=math.floor((v[0]-F(1,2))/2**shift)
            assert hi>=math.ceil((v[1]+F(1,2))/2**shift)
        remaining=set()
        for t0 in product(*(range(lo,hi+1) for lo,hi in boxes)):
            rel=tuple(t0[0]-u for u in t0)
            D=rel[-1]
            if all(-2*D<=c*D-u*K<=2*D for c,u in zip(ds,rel)):
                remaining.add(rel)
        assert sorted(remaining)==list(map(tuple,stop[str(shift)]))
    cert=j["last_vector_interior_RNE_witness"]
    rel=cert["U_normalized"]
    assert stop["7"]==[rel]
    m=cert["m"]
    u=rel[-1]
    for packet in cert["raw"]:
        l=packet["l"]
        aa,bb,cc=[ri(true_ulp(k,l)) for k in (0,m,M-1)]
        assert [hx(((126-8)<<23)+z) for z in (aa,bb,cc)]==packet["outputs=[m0,m6,m7]"]
        assert (aa-bb)*u-(aa-cc)*rel[m]==packet["rank_weighted_residual"]
    w0,w1=[d["rank_weighted_residual"] for d in cert["raw"]]
    assert abs(w0-w1)>2*u==cert["strict_bound"]
    vw=z["B_free_but_the_low_V_is_affine"]
    l0=vw["three_raw_l"]
    ss=[ri(true_ulp(0,l))-ri(true_ulp(7,l)) for l in l0]
    assert ss==vw["natural_rank_contrasts"]
    assert ss[0]-2*ss[1]+ss[2]>4
    t=vw["maximum_words_per_contiguous_affine_low_piece"]
    d0=out("exp-", (L-1)*H)[0]
    k0=d0*(a[0][0]-a[-1][1])*H*H
    assert k0*((t//2))**2>8 and ceil_div(L,t)==vw["necessary_contiguous_low_pieces"]
    return {"verified_V_minimum":low,"max_natural_consecutive_integer_rank_contrasts":mx,
            "verified_V_minimum_for_closed_half_cells":lclosed,
            "allowed_direct_ratio_denominators_remaining_after_each_constraint":check,
            "recomputed_interior_difference":abs(w0-w1),"last_integer_ratio_width":2*u,
            "at_least_affine_low_pieces":vw["necessary_contiguous_low_pieces"]}


def lattice(d,k):
    lows={"floor":k["verified_V_minimum"],"closed_half_cell":k["verified_V_minimum_for_closed_half_cells"]}
    assert k["max_natural_consecutive_integer_rank_contrasts"]==2
    C=d["U_span_cap_for_any_fixed_real_product_scale"]
    assert C=={m:(1<<33)//(n-1) for m,n in lows.items()}
    living={m:set(range(1,cap+1)) for m,cap in C.items()}
    stats=[]
    for p in d["finite_witnesses"]:
        v=[]
        m=p["m"]
        for name in ("lower_words","upper_words"):
            two=[]
            for z in p[name]:
                l=z["l"]
                ranks=[ri(true_ulp(q,l)) for q in (0,m,M-1)]
                assert [hx(((126-8)<<23)+r) for r in ranks]==z["correct_RNE_words"]
                assert [hx((X+q*L+l)|SIGN) for q in (0,m,M-1)]==z["raw_inputs"]
                aa,bb,cc=ranks
                assert aa-bb==z["d_m"] and aa-cc==z["d_7"]
                two.append((aa-bb,aa-cc))
            v.append((two[0][0]-two[1][0],two[0][1]-two[1][1]))
        x,y=v
        lo=F(x[0]-2,x[1])
        hi=F(y[0]+2,y[1])
        assert (lo,hi)==tuple(map(F,p["closed_ratio"]))
        # Independently enumerate integer numerators, then solve the
        # interval of allowed denominators, rather than testing each ratio.
        for mode,cap in C.items():
            possible=set()
            for n in range(1,math.floor(hi*cap)+1):
                a=max(1,math.ceil(n/hi))
                b=min(cap,math.floor(n/lo))
                possible.update(range(a,b+1))
            S=living[mode]
            S.intersection_update(possible)
            assert len(S)==p["remaining_integer_U_spans"][mode]
            if len(S)<=10:
                assert sorted(S)==p["listed_small_remaining_sets"][mode]
        stats.append({mode:len(S) for mode,S in living.items()})
    assert not any(living.values())
    return {"integer_U_span_cap":C,"survivors_after_exact_ratio_intersection":stats}


def budget():
    g=t.HISTORY.read_bytes()
    m=t.HISTORY.with_suffix("").with_suffix(".json").read_bytes()
    d=json.loads(m)
    assert d["scope"]=="custom diagnostic only; no score corpus, hard or seed; optimistic score proxy hard 1, size 0"
    assert d["raw_sha256"]==SHA(g)==t.HASH["history"] and d["source_sha256"]["50"]==t.HASH["#50"]
    b={a:{} for a in t.ARCH}
    for l in gzip.decompress(g).splitlines():
        a,f,w,y,n=json.loads(l)
        if f=="exp":
            b[a][int(w,16)]=n["50"]
    assert all(len(v)==6728 for v in b.values()) and b["rv32im"].keys()==b["thumbv6m"].keys()
    v=(HERE.parent/"footprint-budget/result.json").read_bytes()
    sizes=json.loads(v)["base_total_linked_bytes"]
    fac=math.prod((65536+8192)/(65536+sz) for sz in sizes.values())**.25

    def p(w):
        e=(w>>23)&255
        n=64 if 96<=e<=134 else 4
        j=(w&0x7fffff)//((1<<23)//n)
        x=math.ldexp(1.,e-127)/(3*math.sqrt(2))
        w0=0. if e in (0,255) else (.9 if w&SIGN else .1)*(math.erfc(x*(1+j/n))-math.erfc(x*(1+(j+1)/n)))
        return w0,1/(78*n) if 96<=e<=134 else 0.,1/(512*n)

    opt={}
    for name,test in (
        ("the_single_exponential_row",lambda w:(X|SIGN)<=w<((X+W)|SIGN)),
        ("exp_both_signs_e_minus5_to_2",lambda w: LO<=(w&(SIGN-1))<HI)):
        hist=[]
        for a,ws in b.items():
            for j,k in enumerate((.55,.30,.05)):
                vals=[(p(w)[j],u,test(w)) for w,u in ws.items()]
                v0=math.fsum(x*y for x,y,z in vals)
                assert abs(v0-d["targets"][a]["lanes"]["exp"]["per_source"]["50"][j])<1e-10
                hist.append((k/6,v0,math.fsum(x for x,_,z in vals if z),
                             math.fsum(x*y for x,y,z in vals if not z),math.fsum(x for x,_,z in vals if not z)))
        rt={}
        for add in (0,2):
            proxy=lambda g:fac*math.prod(((m*g+v+add*k)/w)**u for u,w,m,v,k in hist)
            l,h=0.,100.
            for i in range(42):
                m0=(l+h)/2
                if proxy(m0)<=.90:l=m0
                else:h=m0
            rt[add]={"zero_cost_full_hit":proxy(0),"cost_25_full_hit":proxy(25),"uniform_entry_instruction_budget":l if proxy(0)<=.90 else None}
        opt[name]={"development_unique_words":sum(test(w) for w in b["rv32im"]),"ratios_by_outside_instructions":rt}
    return {"only_conditional_exps_replaced":opt,"old_dev_sha256":SHA(g),"old_dev_meta_sha256":SHA(m),
            "footprint_receipt_sha256":SHA(v),"kit":d["kit"],"archive_commit":"c7c132f4513e9b87575578536242d787c9d26813",
            "scope":"Fixed #50 dev, entire 8 KiB including all rear paths, fallback same prior word cost, "
                    "no failures inside eligible zone, other functions and Hard held. No actual implementation costs."}


def main():
    st=t.stamp();t0=perf_counter()
    a=(HERE/"minors.json").read_bytes();b=(HERE/"state.json").read_bytes();c=(HERE/"lattice.json").read_bytes()
    s,u,w=json.loads(a),json.loads(b),json.loads(c)
    for n,d in (s["sources_sha256"]|u["source_sha256"]).items():
        assert SHA((HERE/n).read_bytes())==d
    assert w["state_sha256"]==SHA(b) and w["driver_sha256"]==SHA((HERE/"lattice.py").read_bytes())
    m,n=check_minors(s)
    k=state(u)
    L0=lattice(w,k)
    p=budget()
    r={"start":st,"end":t.stamp(),"wall_seconds":perf_counter()-t0,
       "driver_sha256":SHA((HERE/"audit.py").read_bytes()),"helper_sha256":SHA(FWD.read_bytes()),
       "minors_sha256":SHA(a),"state_sha256":SHA(b),"lattice_sha256":SHA(c),"independent_minor_counts":m,
       "corners_including_repeated_points_rechecked":n,"independent_integer_state_replay":k,
       "unrestricted_integer_product_window_replay":L0,
       "budget":p,"environment":{"platform":platform.platform(),"cpu":os.getenv("PROCESSOR_IDENTIFIER"),"python":sys.version},
       "scope":"Independent exact rational enclosure and raw arithmetic checks; no C prototype, exact-c or ISA/real fallback run."}
    dump("audit.json",r)
    print(k,n,L0)
    print(m)
    print(json.dumps(p["only_conditional_exps_replaced"],indent=2))


if __name__=="__main__":
    main()
