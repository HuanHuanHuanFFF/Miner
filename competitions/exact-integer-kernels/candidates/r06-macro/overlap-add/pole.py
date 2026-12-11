"""Upper bound on whole rows even with free B shifts, reflections and a bonus bit."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
import json
import math
from time import perf_counter

from common import HERE,t,SHA,LO,HI,N,hx,selectors,sample,dump,archive,unpack
from budget import ref_grid,weight,lane_word


def mantissa_intervals(low,high):
    assert 0<low<high
    z=[]
    for e in range(low.bit_length()-1,high.bit_length()):
        s=1<<e
        a,b=max(F(1),F(low,s)),min(F(2),F(high,s))
        assert a<=b
        z.append((a,b))
    return z


def merge(a):
    out=[]
    for l,h in sorted(a):
        if out and l<=out[-1][1]:
            out[-1][1]=max(h,out[-1][1])
        else:
            out.append([l,h])
    return out


def build(rows):
    poles=[]
    for r in rows:
        if r["seam"]:
            continue
        lane=r["lane"]
        w=int(r["common_raw_base"],16)
        ey=r["output_binades"][0]
        ends=[]
        for reflect in product((0,1),repeat=2):
            pair=[sample(lane,w,m,0,reflect,ey=ey) for m in (0,255)]
            delta=abs(pair[1][1]-pair[0][1])
            assert delta>2
            ends.append({"reflection":reflect,"inputs_and_RNE":[[hx(x),hx(y)] for x,y in pair],"abs_rank_diff":delta})
        ivs={}
        for k in (0,1):
            r0=k+1
            intervals=merge([ab for q in ends for ab in mantissa_intervals(q["abs_rank_diff"]-r0,q["abs_rank_diff"]+r0)])
            ivs[k]=[list(map(str,ab)) for ab in intervals]
        poles.append({"lane":lane,"base":hx(w),"B_selector":selectors(w)[0],"ordered_reflections":ends,
                      "relaxed_closed_normalized_B_difference_bands":ivs})
    return poles


def states(rows,poles,K,ignore_intra_row=False):
    all0={(r["lane"],r["common_raw_base"]):r for r in rows}
    scope="ordinary_joint_floor_veto" if not K else "even_with_arbitrary_extra_bit_veto"
    by=[defaultdict(lambda:(set(),set())),defaultdict(lambda:(set(),set()))]
    for p in poles:
        k=p["lane"],p["base"]
        if all0[k][scope] and not ignore_intra_row:
            continue
        y=by[p["B_selector"]]
        for pair in p["relaxed_closed_normalized_B_difference_bands"][str(K)]:
            l,h=map(F,pair)
            y[l][0].add(k)
            y[h][1].add(k)
    opts=[]
    for g in by:
        cur=set()
        options={frozenset()}
        for _,(start,stop) in sorted(g.items()):
            assert cur.isdisjoint(start)
            cur.update(start)   # Inclusive endpoints, a generous relaxation.
            assert stop<=cur
            options.add(frozenset(cur))
            cur.difference_update(stop)
        assert not cur
        opts.append(sorted((tuple(sorted(x)) for x in options),key=lambda x:(len(x),x)))
    return opts


def cost(rows,by_mode):
    rr={(r["lane"],int(r["common_raw_base"],16)):r["seam"] for r in rows}
    old,ref=ref_grid()
    b=(HERE.parent/"footprint-budget/result.json").read_bytes()
    sz=json.loads(b)["base_total_linked_bytes"]
    sz8=math.prod((65536+8192)/(65536+a) for a in sz.values())**.25
    data={}
    for (a,f),seq in old.items():
        for i,omega in enumerate((.55,.30,.05)):
            all_=0.;mass=0.;seam=[];on=defaultdict(list)
            for w,n in seq.items():
                h=weight(f,w)[i]
                all_+=h*n
                mass+=h
                l,z=lane_word(f,w)
                if LO<=z<HI and h:
                    row=LO+((z-LO)//N)*N
                    if rr[l,row]:
                        seam.append((h,n))
                    else:
                        on[l,hx(row)].append((h,n))
            data[a,f,i]=(omega/6,all_,mass,seam,on)

    def model(options,hit,miss):
        logs=[]
        for g,base,ma,seam,on in data.values():
            val=lambda cells:math.fsum(w*max(0.,a+miss-hit) for w,a in cells)
            save={s:val(p) for s,p in on.items()}
            q=math.fsum(max(math.fsum(save.get(r,0.) for r in x) for x in states_) for states_ in options)
            # Free production of every seam word and a different B value per
            # target/function/weight group; this only lowers the proxy.
            new=max(0.,base+miss*ma-val(seam)-q)
            logs.append((new/base)**g)
        return sz8*math.prod(logs)

    rt={}
    for K,options in by_mode.items():
        t0={}
        for outside in (0,2):
            lo,hi=0.,100.
            v0=model(options,lo,outside)
            assert model(options,hi,outside)>.90
            for i in range(36):
                mid=(lo+hi)/2
                if model(options,mid,outside)<=.90:lo=mid
                else:hi=mid
            t0[f"miss_transfer_{outside}"]={"optimistic_proxy_at_25":model(options,25.,outside),
                                            "optimistic_proxy_at_0":v0,
                                            "complete_uniform_hit_budget_at_0p90": lo if v0<=.90 else None}
        rt[K]=t0
    return {"8KiB_total_size_factor":sz8,"optimistic_row_selector_paid_hit":rt,
            "old_reference":ref,"size_ref_sha256":SHA(b)}


def main():
    start=t.stamp();t0=perf_counter()
    b=(HERE/"screen.json").read_bytes()
    doc=json.loads(b)
    rows=unpack("rectangle-rows.jsonl.gz",doc["reference_ledger"])
    P=build(rows)
    sink="normalized-B-intervals.jsonl.gz"
    d=archive(sink,P)
    P=unpack(sink,d)  # freeze the JSON index/width before the development model.
    modes={k:states(rows,P,k) for k in (0,1)}
    c=cost(rows,modes)
    r={"start":start,"end":t.stamp(),"wall_seconds":perf_counter()-t0,
       "driver_sha256":SHA((HERE/"pole.py").read_bytes()),"screen_sha256":SHA(b),"rational_intervals":d,
       "largest_single_B_selectable_nonseam_rows_without_mixed_veto":{
           k:[len(max(g,key=len)) for g in states(rows,P,k,True)] for k in (0,1)},
       "largest_single_B_selectable_nonseam_rows_after_mixed_veto":{
           k:[len(max(g,key=len)) for g in t] for k,t in modes.items()},
       "certificate_scope":"Whole-row hit or not. Canonical mid 0..255 at a fixed low index. "
                           "Common B difference up to per-row power-of-two shifts, sign, "
                           "and all four independent digit reflections. Free C, offsets, "
                           "and K=1 arbitrary post-floor bit. Closed bands overapproximate true feasibility. "
                           "No private mid slope or independent arbitrary amplitude."
    }|c
    dump("pole.json",r)
    print(r["largest_single_B_selectable_nonseam_rows_without_mixed_veto"])
    print(r["largest_single_B_selectable_nonseam_rows_after_mixed_veto"])
    print(json.dumps(c["optimistic_row_selector_paid_hit"],indent=2))


if __name__=="__main__":
    main()
