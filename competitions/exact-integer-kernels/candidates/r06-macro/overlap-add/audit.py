"""Independent positive-series RNE, exact row/selector certificate replay."""
from bisect import bisect_left,bisect_right
from collections import Counter,defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import accumulate,product
import json
import math
import platform
import sys
from time import perf_counter

from common import HERE,FWD,t,SHA,LO,HI,LANES,P2,N,M,L,DM,DL
from common import hx,e_in,h_in,selectors,coord,exponent,rank,val,raw,mixed,unpack,dump
from budget import ref_grid,weight,lane_word

R=1<<320


@lru_cache(None)
def positive(z):
    n,d=z.numerator,z.denominator
    assert 0<n<=8*d
    a=b=X=Y=R
    for k in range(1,161):
        a=a*n//(d*k)
        b=-(-b*n//(d*k))
        X+=a
        Y+=b
    Y+=-(-b*n*162//(161*(162*d-n)))
    return F(X,R),F(Y,R)


def output(l,w):
    return val(l,positive(coord(w)))


def endpoint(l,w,xy,ref):
    m,k=xy
    v=w+(M-1-m if ref[0] else m)*L+(L-1-k if ref[1] else k)
    return [hx(raw(l,v)),hx(rank(output(l,v)))]


def views(s,rows):
    tot=Counter()
    by={}
    for r,(f,w) in zip(rows,product(LANES,range(LO,HI,N))):
        assert (r["lane"],r["common_raw_base"],r["input_exponent"])==(f,hx(w),e_in(w))
        A,B=output(f,w),output(f,w+N-1)
        es=list(map(lambda a:exponent(a[0]),(A,B)))
        assert es==list(map(lambda a:exponent(a[1]),(A,B)))==r["output_binades"]
        tot["rows"]+=1
        by[f,hx(w)]=r
        if es[0]!=es[1]:
            assert r["seam"]
            tot["seams"]+=1
            continue
        assert not r["seam"]
        if f.startswith("exp"):
            k=min(A[0],B[0])
        else:
            u=output("sigmoid-",w+N-1)[0]
            v=output("sigmoid-",w)[1]
            k=min(2*d**3-3*d**2+d for d in (u,v))*(1+(f=="tanh"))
        true=k*P2(2*e_in(w)-20+23-es[0])
        assert (true>3)==r["ordinary_joint_floor_veto"]
        assert (true>5)==r["even_with_arbitrary_extra_bit_veto"]
        tot["veto"]+=true>3
        tot["veto_even_extra_bit"]+=true>5
    seen=bytearray(N)
    p,q=(DM*L),DL
    cells=0
    for a in range(N):
        if a&(p|q):
            continue
        for b in (a,a^p,a^q,a^p^q):
            assert not seen[b] and a>>18==b>>18
            seen[b]=1
        cells+=1
    assert all(seen) and cells==N//4
    for k,l in (("veto","plain"),("veto_even_extra_bit","extra_bit")):
        tot[f"distinct_forced_failures_at_least_{l}"]=cells*tot[k]
    assert tot==s["totals"]
    checked={}
    for x in list(s["finite_exact_RNE_witnesses_checked_analytically"].values())+[s["nontrivial_finite_carry_range_witness"]]:
        f=x["lane"]
        w=int(x["base"],16)
        m,l=x["digit_steps"]
        p=[endpoint(f,w,u,(0,0)) for u in ((0,0),(m,0),(0,l),(m,l))]
        assert p==x["inputs_outputs"]
        K=mixed([int(y,16) for _,y in p])
        assert K==x["signed_mixed_integer"] and abs(K)//2==x["least_integer_range_width_for_arbitrary_post_floor_carry"]
        checked.update({(f,a):b for a,b in p})
    # If the extra bit is weighted by an arbitrary row constant d rather
    # than one ULP, every rectangle has to be within 1 of 0, d or 2*d
    # in absolute mixed rank. Two sizes in the very same row conflict.
    x=s["nontrivial_finite_carry_range_witness"]
    w=int(x["base"],16)
    p=[endpoint(x["lane"],w,u,(0,0)) for u in ((0,0),(DM,0),(0,DL),(DM,DL))]
    k=abs(mixed([int(y,16) for _,y in p]))
    K=abs(x["signed_mixed_integer"])
    assert 1<k and K>2*(k+1)+1
    return by,cells,len(checked),{"base":x["base"],"small_rectangle_abs_mixed":k,
                                 "large_rectangle_abs_mixed":K,
                                 "small_rectangle_input_output_words":p,
                                 "small_rectangle_forces_abs_weight_at_most":k+1,
                                 "large_rectangle_minimum_abs_weight":str(F(K-1,2))}


AXES=(((0,0),(255,0)),((511,0),(511,1023)))
CORNER=((0,0),(255,0),(0,1023),(255,1023))


def one_packet(p,which):
    u=[endpoint(p["lane"],int(p["base"],16),x,p["reflection_mid_low"]) for x in which]
    assert u==p["input_and_true_RNE_words"]
    r=[int(x[1],16) for x in u]
    assert r==p["rank_vector"]
    return r


def edge_paths(s):
    out=[abs(a-b) for a,b in [one_packet(p,i) for p,i in zip(s["edges"],AXES)]]
    assert out==s["oriented_magnitudes"]
    return out


def audit_shared(j):
    tag=j["by_reflection_same_unit_exp_pair"]
    totals=[]
    for g in tag.values():
        d,e=map(edge_paths,g["separate_rectangle_edge_pairs"])
        a,b=[mixed(one_packet(r,CORNER)) for r in g["shared_U_cube_corners"]]
        z=[*(abs(x-y) for x,y in zip(d,e)),abs(abs(a)-abs(b))]
        assert min(z[:2])>=4 and z[-1]>=8
        assert [a,b]==g["mixed_integer_before_sign"]
        totals.append(z)
    assert [min(x) for x in zip(*totals)]==j["weakest_absolute_gaps_for_H_mid_H_low_H_cube"]
    n=0
    for p in j["cross_lane_all_reflections_exp_plus_vs_tanh"].values():
        a,b=map(edge_paths,p["exp_and_tanh_edges"])
        b0,b1=[(F(x-2,y+2),F(x+2,y-2)) for x,y in zip(a,b)]
        l,h=b1[0]/b0[1],b1[1]/b0[0]
        assert (l,h)==tuple(map(F,p["relative_low_over_mid"]))
        assert F(1,2)<l<h<2 and not l<=1<=h
        n+=1
    assert n==len(tag)==16
    for p in j["legal_d_to_tanh_and_sigmoid_plus_control"].values():
        scale=p["scale_ratio_for_exact_affine_transport"]
        a,b=map(edge_paths,p["edges"])
        assert all(F(x-1,y+1)<scale<F(x+1,y-1) for x,y in zip(a,b))
    return n


def bands(spans):
    x=sorted({u for p in spans.values() for ab in p for u in ab})
    y={r:[(bisect_left(x,a),bisect_right(x,b)) for a,b in v] for r,v in spans.items()}
    return len(x),y


def peak(b,benefit):
    n,Y=b
    c=[0]*(n+1)
    for k,vs in Y.items():
        a=benefit.get(k,0)
        for i,j in vs:
            c[i]+=a
            c[j]-=a
    return max(accumulate(c),default=0)


def pole_audit(a,by):
    P=unpack("normalized-B-intervals.jsonl.gz",a["rational_intervals"])
    assert len(P)==sum(not r["seam"] for r in by.values())
    allb={k:[{},{}] for k in (0,1)}
    distinct=set()
    endpoints=0
    for p in P:
        f,w=p["lane"],p["base"]
        b=int(w,16)
        key=(f,w)
        assert key not in distinct and not by[key]["seam"]
        distinct.add(key)
        sel=selectors(b)[0]
        assert sel==p["B_selector"]
        delta=[]
        for g,flags in zip(p["ordered_reflections"],product((0,1),repeat=2)):
            assert list(flags)==g["reflection"]
            q=[endpoint(f,b,xy,flags) for xy in AXES[0]]
            assert q==g["inputs_and_RNE"]
            d=abs(int(q[1][1],16)-int(q[0][1],16))
            assert d==g["abs_rank_diff"]
            delta.append(d)
            endpoints+=2
        for K in (0,1):
            s=K+1
            direct=[]
            for d in delta:
                w0,w1=(d-s),(d+s)
                l,h=w0.bit_length()-1,w1.bit_length()-1
                if l==h:
                    direct.append((F(w0,1<<l),F(w1,1<<l)))
                else:
                    assert h==l+1
                    direct.extend(((F(w0,1<<l),F(2)),(F(1),F(w1,1<<h))))
            outs=[tuple(map(F,v)) for v in p["relaxed_closed_normalized_B_difference_bands"][str(K)]]
            assert all(l[1]<r[0] for l,r in zip(outs,outs[1:]))
            q=sorted({v for l in direct+outs for v in l})
            for x in q+[(l+h)/2 for l,h in zip(q,q[1:])]:
                assert any(l<=x<=h for l,h in direct)==any(l<=x<=h for l,h in outs)
            allb[K][sel][key]=outs
    modes={}
    for K in (0,1):
        tag="even_with_arbitrary_extra_bit_veto" if K else "ordinary_joint_floor_veto"
        for stage in ("without_mixed_veto","after_mixed_veto"):
            z=[{k:v for k,v in s.items() if stage=="without_mixed_veto" or not by[k][tag]}
               for s in allb[K]]
            s=[bands(g) for g in z]
            assert [peak(t,dict.fromkeys(q,1)) for t,q in zip(s,z)]==a["largest_single_B_selectable_nonseam_rows_"+stage][str(K)]
            if stage=="after_mixed_veto":
                modes[K]=s
    # Recompute the price at 25 without the primary endpoint-set enumeration.
    old,ref=ref_grid()
    assert ref==a["old_reference"]
    Z=a["8KiB_total_size_factor"]
    prices={}
    for K,cells in modes.items():
        for extra in (0,2):
            factors=[]
            for (ar,f),z in old.items():
                for i,wgt in enumerate((.55,.30,.05)):
                    total=math.fsum(weight(f,w)[i]*n for w,n in z.items())
                    miss_base=math.fsum(weight(f,w)[i]*(n+extra) for w,n in z.items())
                    w_hit=defaultdict(float)
                    seam=0.
                    for w,n in z.items():
                        fn,v=lane_word(f,w)
                        if LO<=v<HI:
                            x=fn,hx(LO+((v-LO)//N)*N)
                            gain=weight(f,w)[i]*max(0,n+extra-25)
                            if by[x]["seam"]:
                                seam+=gain
                            else:
                                w_hit[x]+=gain
                    c=miss_base-seam-math.fsum(peak(v,w_hit) for v in cells)
                    factors.append((c/total)**(wgt/6))
            h=Z*math.prod(factors)
            opt=a["optimistic_row_selector_paid_hit"][str(K)][f"miss_transfer_{extra}"]["optimistic_proxy_at_25"]
            assert abs(h-opt)<1e-13 and h>.90
            prices[f"{K}:{extra}"]=h
    return endpoints,prices


def main():
    st=t.stamp();t0=perf_counter()
    docs={}
    digs={}
    for f in ("screen","shared","budget","pole"):
        g=(HERE/(f+".json")).read_bytes()
        j=json.loads(g)
        for n,d in j.get("sources_sha256",{}).items():
            assert SHA((HERE/n).read_bytes())==d
        if "driver_sha256" in j:
            assert SHA((HERE/(f+".py")).read_bytes())==j["driver_sha256"]
        docs[f]=j
        digs[f+".json"]=SHA(g)
    s,j,b,a=(docs[f] for f in ("screen","shared","budget","pole"))
    assert b["screen_sha256"]==a["screen_sha256"]==digs["screen.json"]
    rows=unpack("rectangle-rows.jsonl.gz",s["reference_ledger"])
    assert len(rows)==640
    by,cells,finite,weighted=views(s,rows)
    n=audit_shared(j)
    endpoints,prices=pole_audit(a,by)
    o=t.RUNTIME.parent/"eik-100x-audit/retained-research-files.json"
    r=json.loads(o.read_bytes())
    legacy={}
    for f in ("screen.py","screen.c","screen.json"):
        k="bipartite-rne/"+f
        v=(HERE.parents[1]/"r05-resume"/k).read_bytes()
        assert SHA(v)==r[k]["sha256"] and len(v)==r[k]["bytes"]
        legacy[k]=SHA(v)
    put={"start":st,"end":t.stamp(),"wall_seconds":perf_counter()-t0,
         "driver_sha256":SHA((HERE/"audit.py").read_bytes()),"helper_sha256":SHA(FWD.read_bytes()),"receipts":digs,
         "independent_natural_rows":len(by),"fundamental_packed_rectangles":cells,
         "separate_finite_ML_RNE_words":finite,"shared_reflection_modes_rechecked":n,
         "single_arbitrarily_weighted_carry_bit_refutation":weighted,
         "overlap_B_endpoint_RNE_checks":endpoints,"independent_model_replay_at_25":prices,
         "fixed_old_shape_inputs":legacy,"environment":{"platform":platform.platform(),"python":sys.version},
         "scope":"Exact integer fractions and independent positive-series RNE. No exact-c candidate, ISA, "
                 "score/Hard/confirmation words, or target fallback."}
    dump("audit.json",put)
    print(json.dumps(put,indent=2))


if __name__=="__main__":
    main()
