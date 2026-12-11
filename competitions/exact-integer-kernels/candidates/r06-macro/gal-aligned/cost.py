"""A deliberately optimistic development budget, after the shapes are frozen."""
from collections import Counter
import gzip
import json
import math
import struct

from common import HERE,FWD,t,SHA,FIRST,END,B,P,N,hx,guess,rank_to_word,load,dump,archive


def weight(w):
    e=(w>>23)&255
    n=64 if 96<=e<=134 else 4
    q=(w&0x7fffff)//((1<<23)//n)
    t0=0.
    if 1<=e<=254:
        h=math.ldexp(1.,e-127)/(3*math.sqrt(2))
        t0=(.9 if w>>31 else .1)*(math.erfc(h*(1+q/n))-math.erfc(h*(1+(q+1)/n)))
    return t0,1/(78*n) if 96<=e<=134 else 0.,1/(512*n)


def dev_grid():
    g=t.HISTORY.read_bytes()
    meta=t.HISTORY.with_suffix("").with_suffix(".json").read_bytes()
    ref=json.loads(meta)
    assert ref["scope"]=="custom diagnostic only; no score corpus, hard or seed; optimistic score proxy hard 1, size 0"
    assert SHA(g)==ref["raw_sha256"]==t.HASH["history"]
    assert ref["source_sha256"]["50"]==t.HASH["#50"]
    ws={a:{} for a in t.ARCH}
    for l in gzip.decompress(g).splitlines():
        ar,fn,w,y,n=json.loads(l)
        if fn=="exp":
            ws[ar][int(w,16)]=(int(y,16),n["50"])
    for ar,r in ws.items():
        assert len(r)==6728
        v=ref["targets"][ar]["lanes"]["exp"]["per_source"]["50"]
        for i,q in enumerate(v):
            assert abs(math.fsum(weight(w)[i]*n for w,(_,n) in r.items())-q)<1e-10
    assert ws["rv32im"].keys()==ws["thumbv6m"].keys()
    return ws,{"seed":None,"fixed_dev_sha256":SHA(g),"meta_sha256":SHA(meta),
               "kit":ref["kit"],"archive_commit":"c7c132f4513e9b87575578536242d787c9d26813",
               "public_50_source_sha256":t.HASH["#50"]}


def paths(w,want,rows):
    if not FIRST<=w<END:
        return False,False,False,"outside",None
    ii,j=divmod(w-FIRST,N)
    r=rows[ii]
    fit=any(a<=j<=b for a,b in r["ceiling_intervals"])
    if not r["packed"]:
        return fit,False,False,"seam" if r["seam"] else "no_anchor",None
    q=r["packed"]
    m=q&((1<<17)-1)
    a=((q>>17)&255)+N//2-128
    ey=((q>>25)&15)-12
    k=q>>29
    d=P-r["e"]
    assert a==r["chosen"] and ey==r["output_binades"][0]
    port=(m*(a-j)+(1<<(d-1)))&((1<<d)-1)
    guard=k!=0 and min(port,(1<<d)-port)>k*(1<<(d-4))
    y=rank_to_word(ey,round(guess(ey,m,j,a,r["e"])))
    good=y==want
    assert (not guard or good) and (not good or fit),(hx(w),hx(want),hx(y),q)
    return fit,guard,good,"anchor",hx(y)


def main():
    start=t.stamp()
    doc,rows,tbl,screen_sha=load()
    assert [r["packed"] for r in rows]==list(struct.unpack("<"+str(len(rows))+"I",tbl))
    model=(HERE.parent/"footprint-budget/result.json").read_bytes()
    sizes=json.loads(model)["base_total_linked_bytes"]
    old,stamp=dev_grid()
    a0=old["rv32im"]
    assert all(old["thumbv6m"][w][0]==y for w,(y,_) in a0.items())
    paths0={w:paths(w,y,rows) for w,(y,_) in a0.items()}
    counts=Counter()
    for p,g,h,route,_ in paths0.values():
        counts[route]+=1
        counts["oracle_ceiling_words"]+=p
        counts["uniform_guard_words"]+=g
        counts["chosen_unguarded_correct_words"]+=h
    logs=[0.]*3
    info={}
    trace=[]
    for ar,ws in old.items():
        groups=[]
        for i in range(3):
            base=math.fsum(weight(w)[i]*n for w,(_,n) in ws.items())
            pay=[math.fsum(weight(w)[i]*n for w,(_,n) in ws.items() if not paths0[w][j]) for j in range(3)]
            group_label=("Typical","Wide","Uniform")[i]
            groups.append([group_label,base,*pay,
                           math.fsum(weight(w)[i] for w,p in paths0.items() if p[0])])
            for j,n in enumerate(pay):
                logs[j]+=(.55,.30,.05)[i]*math.log(n/base)/6
        info[ar]=groups
        for w,(y,n) in sorted(ws.items()):
            fit,guard,good,route,pred=paths0[w]
            trace.append([ar,hx(w),hx(y),n,fit,guard,good,route,pred])
    geom=list(map(math.exp,logs))
    prices={}
    for n in (0,len(tbl),12288):
        m=math.prod((65536+n)/(65536+b) for b in sizes.values())**.25
        prices[n]={"size_factor":m,"zero_cost_per_word_choose_any_aligned_anchor":m*geom[0],
                   "zero_cost_selected_anchor_and_uniform_guard":m*geom[1],
                   "zero_cost_selected_anchor_oracle_correctness":m*geom[2]}
    r={"start":start,"end":t.stamp(),"driver_sha256":SHA((HERE/"cost.py").read_bytes()),
       "screen_sha256":screen_sha,"helper_sha256":SHA(FWD.read_bytes()),"development_provenance":stamp,
       "size_model_sha256":SHA(model),"frozen_reference_bytes_by_target":sizes,
       "unique_dev_words":len(a0),"word_counts":counts,
       "groups_schema":["group","old_total","pay_old_only_outside_ceiling","pay_old_only_outside_uniform_guard",
                        "pay_old_only_where_no_chosen_exact","ceiling_raw_weight"],
       "groups_by_target":info,"hypothetical_instruction_factors":geom,
       "proxy_by_total_link_bytes_each_target":prices,"oracle_upper_candidate_trace":archive("development-ceiling.jsonl.gz",trace),
       "scope":"Possibly correct eligible words 'run' for ZERO instructions with a free arbitrary guard and free "
               "per-word choice of every feasible aligned anchor; no dispatch or transfer. All misses and other exp "
               "words retain exact same word #50 cost; the other 2 functions and Hard contribution stay unchanged. "
               "8 KiB is already all table (no space credited for code/fallback). 0 B is impossible stress only. "
               "This is an optimistic fixed development comparison, not real target code, fallback expense or official score."}
    dump("cost.json",r)
    print(counts)
    print(json.dumps(prices,indent=2))


if __name__=="__main__":
    main()
