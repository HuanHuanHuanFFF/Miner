"""Independent mixed axes: H x mid, H x low, H x mid x low, and cross-lane."""
from fractions import Fraction as F
from itertools import product
from time import perf_counter

from common import HERE,t,SHA,M,L,N,hx,selectors,coord,exponent,expbox,val,sample,mixed,text,dump

W0,W1=0x40080000,0x40280000
AXES=(((0,0),(255,0)),((511,0),(511,1023)))
CORNER=((0,0),(255,0),(0,1023),(255,1023))
REFS=tuple(product((0,1),repeat=2))


def band(f,w):
    ey=[exponent(q) for j in (0,N-1) for q in val(f,expbox(coord(w+j)))]
    assert len(set(ey))==1,(f,hx(w),ey)
    return ey[0]


def data(f,w,r,xy):
    ey=band(f,w)
    seq=[sample(f,w,m,l,r,ey=ey) for m,l in xy]
    return {"lane":f,"base":hx(w),"reflection_mid_low":r,"out_binade":ey,
            "input_and_true_RNE_words":[[hx(x),hx(y)] for x,y in seq],"rank_vector":[y for x,y in seq]}


def paths(l,w,r):
    D=[data(l,w,r,xy) for xy in AXES]
    ds=[abs(u-v) for u,v in (q["rank_vector"] for q in D)]
    return {"edges":D,"oriented_magnitudes":ds}


def ratio(v,w,s):
    assert min(v,w)>s
    return F(v-s,w+s),F(v+s,w-s)


def main():
    st=t.stamp();t0=perf_counter()
    assert selectors(W0)==selectors(W1)==(0,1)
    H={}
    Vwest=[]
    for a,b in product(REFS,repeat=2):
        P,Q=paths("exp+",W0,a),paths("exp+",W1,b)
        deltas=[abs(x-y) for x,y in zip(P["oriented_magnitudes"],Q["oriented_magnitudes"])]
        # Drift within a common table/shift exceeds even the relaxed radius with one extra bit.
        assert all(d>=4 for d in deltas)
        p,q=data("exp+",W0,a,CORNER),data("exp+",W1,b,CORNER)
        u,v=map(lambda x:mixed(x["rank_vector"]),(p,q))
        g=abs(abs(u)-abs(v))
        assert g>=8
        H[str(a+b)]={"mid_low_abs_differences":deltas,"joint_abs_mixed_difference":g,
                       "separate_rectangle_edge_pairs":[P,Q],"shared_U_cube_corners":[p,q],
                       "mixed_integer_before_sign":[u,v]}
        Vwest.append(deltas+[g])
    assert band("exp+",W0)==band("exp+",W1)

    cross={}
    for a,b in product(REFS,repeat=2):
        P,Q=paths("exp+",W0,a),paths("tanh",W0,b)
        C=[ratio(i,j,2) for i,j in zip(P["oriented_magnitudes"],Q["oriented_magnitudes"])]
        low,hi=C[1][0]/C[0][1],C[1][1]/C[0][0]
        assert F(1,2)<low<hi<2 and (hi<1 or low>1)
        cross[str(a+b)]={"exp_and_tanh_edges":[P,Q],"common_scale_interval_from_mid":text(C[0]),
                         "common_scale_interval_from_low":text(C[1]),"relative_low_over_mid":text((low,hi))}

    ok={}
    D=paths("sigmoid-",W0,(0,0))
    for f,q in (("tanh",4),("sigmoid+",8)):
        E=paths(f,W0,(0,0))
        box=[ratio(a,b,1) for a,b in zip(D["oriented_magnitudes"],E["oriented_magnitudes"])]
        assert all(l<q<h and not l<1<h for l,h in box)
        ok[f]={"scale_ratio_for_exact_affine_transport":q,"boxes":list(map(text,box)),"edges":[D,E]}
    put={"start":st,"sources_sha256":{n:SHA((HERE/n).read_bytes()) for n in ("common.py","shared.py")},
         "same_selector_pair_of_rows":[hx(W0),hx(W1)],"by_reflection_same_unit_exp_pair":H,
         "weakest_absolute_gaps_for_H_mid_H_low_H_cube":[min(v) for v in zip(*Vwest)],
         "cross_lane_all_reflections_exp_plus_vs_tanh":cross,"legal_d_to_tanh_and_sigmoid_plus_control":ok,
         "scope":"Each axis cancels terms at fixed index, four independent within-digit reflection flags. "
                 "First family fixes effective unit and cancels each shared table (H x mid and H x low) "
                 "or grants private A/B/C and cancels a shared joint U (H x mid x low). "
                 "Second family grants arbitrary positive row scales plus independent per-lane per-table shifts "
                 "by powers of two, output sign/offset free, and extra arbitrary bit. "
                 "Codec-dependent cross-digit permutations or extra private affine slopes excluded here."}
    put["end"]=t.stamp()
    put["wall_seconds"]=perf_counter()-t0
    dump("shared.json",put)
    print(put["weakest_absolute_gaps_for_H_mid_H_low_H_cube"],len(cross))
    print({k:(v["scale_ratio_for_exact_affine_transport"],v["boxes"]) for k,v in ok.items()})


if __name__=="__main__":
    main()
