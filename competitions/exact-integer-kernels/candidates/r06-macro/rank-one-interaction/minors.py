"""Compare two preselected 2x2 minors in each clean raw row, no table fit."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from time import perf_counter

from common import HERE,t,SHA,LO,HI,M,L,W,LANES,X,P2,hx,raw,x,e_real,box,val,ri,scale,span,mul,gap,diff,mbox,text,dump,archive

CHOICES={
    "anchored":(((0,3),(0,7)),((0,L//2),(0,L-1))),
    "disjoint":(((0,3),(4,7)),((0,L//2-1),(L//2,L-1))),
}


def row(f,w):
    out={"projection":f,"common_base":hx(w)}
    a=[val(f,box(x(w+j))) for j in (0,W-1)]
    es=[[e_real(z) for z in ab] for ab in a]
    assert all(e[0]==e[1] for e in es)
    e0,e1=[p[0] for p in es]
    rr=[((q+126)<<23)+ri(scale(P2(23-q),z)) for q,z in zip((e0,e1),a)]
    clean=e0==e1==((rr[0]>>23)-127)==((rr[1]>>23)-127)
    if not clean:
        return out|{"seam":True,"true_exponents":[e0,e1]}
    e=e0
    out|={"seam":False,"e_y":e,"minors":{}}
    for name,(ms,ls) in CHOICES.items():
        Q=[]
        for ((m0,m1),(l0,l1)) in product(ms,ls):
            w0=[w+m*L+l for m,l in ((m0,l0),(m1,l0),(m0,l1),(m1,l1))]
            a=[scale(P2(23-e),val(f,box(x(j)))) for j in w0]
            y=[ri(p) for p in a]
            Q.append({"raw_input_true_RNE":[[hx(raw(f,j)),hx(((e+126)<<23)+n)] for j,n in zip(w0,y)],
                      "integer_mixed":diff(y),"true_mixed_interval":text(mbox(a))})
        D=[j["integer_mixed"] for j in Q]
        E=[tuple(map(F,j["true_mixed_interval"])) for j in Q]
        ys=[(j-2,j+2) for j in D]
        ns=[span(j,F(1,4)) for j in E]
        def pairs(q):
            return mul(q[0],q[3]),mul(q[1],q[2])
        gp,gt=gap(*pairs(ys)),gap(*pairs(ns))
        if f.startswith("exp"):
            assert gp<=0 and gt<=0 and gap(*pairs(E))<=0
        rec={"RNE_product_gap":gp,"forward_1p16_product_gap":str(gt),"RNE_veto":gp>0,"forward_1p16_veto":gt>0,
             "integer_mixed":D}
        if (w==X and f=="sigmoid-" and name=="disjoint") or (f in ("sigmoid+","tanh") and w==0x40000000 and name=="disjoint"):
            rec|={"witness_corners":Q,"RNE_two_product_intervals":list(map(text,pairs(ys))),
                  "forward_two_product_intervals":list(map(text,pairs(ns)))}
        out["minors"][name]=rec
    return out


def main():
    s=t.stamp();tic=perf_counter()
    rows=[row(f,w) for f,w in product(LANES,range(LO,HI,W))]
    by={f:{"clean_rows":0,"seams":0,"RNE_failed_rows":0,"forward_failed_rows":0,
           "RNE_failed_minors":0,"forward_failed_minors":0} for f in LANES}
    witnesses={}
    for r in rows:
        f=r["projection"]
        k=by[f]
        if r["seam"]:
            k["seams"]+=1
            continue
        k["clean_rows"]+=1
        M=r["minors"]
        for t0,t1 in (("RNE","RNE_veto"),("forward","forward_1p16_veto")):
            n=sum(p[t1] for p in M.values())
            k[t0+"_failed_rows"]+=bool(n)
            k[t0+"_failed_minors"]+=n
        if "witness_corners" in M["disjoint"]:
            witnesses[f]=r
    assert witnesses["sigmoid-"]["minors"]["disjoint"]["RNE_veto"]
    assert all(witnesses[f]["minors"]["disjoint"]["forward_1p16_veto"] for f in ("sigmoid+","tanh"))
    out={"start":s,"sources_sha256":{n:SHA((HERE/n).read_bytes()) for n in ("common.py","minors.py")},
         "fixed_raw_split_hi_mid_low":[3,3,17],"common_domain":[hx(LO),hx(HI)],"rectangle_choices":CHOICES,
         "nominal_geometry":{"one_state_4B_per_prefix_exp_two_signs_e_minus5_to_2":4096,
                             "same_plus_one_common_D_prefix_bank":6144,
                             "note":"States alone; not a proof of storing both anchor and amplitude, no low producer/dispatch/fallback credited."},
         "total_rows":len(rows),"minor_tested_rows":sum(v["clean_rows"] for v in by.values()),
         "by_projection":by,"finite_witness":witnesses,"ledger":archive("minor-rows.jsonl.gz",rows),
         "scope":"Same true and rounded output binade. Closed ±2 mixed-rank boxes around exact RNE, or ±1/4 "
                 "around directed true mixed for 1/16-ULP forward envelope. Free private real A/B/U/V, gauge, bias, "
                 "single last floor. Disjoint boxes veto; overlap does not prove RNE feasibility."}
    out["end"]=t.stamp()
    out["wall_seconds"]=perf_counter()-tic
    dump("minors.json",out)
    print(by)
    print({f:(r["common_base"],r["minors"]["disjoint"]["integer_mixed"],r["minors"]["disjoint"]["RNE_product_gap"]) for f,r in witnesses.items()})


if __name__=="__main__":
    main()
