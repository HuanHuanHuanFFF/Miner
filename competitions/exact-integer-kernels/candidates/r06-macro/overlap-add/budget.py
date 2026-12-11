"""Conditional cost ceilings for a guardless whole-row dispatch only."""
from collections import defaultdict
import gzip
import json
import math
from time import perf_counter

from common import HERE,FWD,t,SHA,SIGN,LO,HI,N,dump,unpack


def ref_grid():
    raw=t.HISTORY.read_bytes()
    m=t.HISTORY.with_suffix("").with_suffix(".json").read_bytes()
    ref=json.loads(m)
    assert ref["scope"]=="custom diagnostic only; no score corpus, hard or seed; optimistic score proxy hard 1, size 0"
    assert SHA(raw)==ref["raw_sha256"]==t.HASH["history"]
    assert ref["source_sha256"]["50"]==t.HASH["#50"]
    ws=defaultdict(dict)
    for line in gzip.decompress(raw).splitlines():
        a,f,w,y,n=json.loads(line)
        w=int(w,16)
        assert w not in ws[a,f]
        ws[a,f][w]=n["50"]
    assert len(ws)==6 and all(len(q)==6728 for q in ws.values())
    for (a,f),v in ws.items():
        q=ref["targets"][a]["lanes"][f]["per_source"]["50"]
        p=[math.fsum(weight(f,w)[i]*c for w,c in v.items()) for i in range(3)]
        assert all(abs(x-y)<1e-10 for x,y in zip(p,q))
    return ws,{"old_dev_sha256":SHA(raw),"old_dev_meta_sha256":SHA(m),
               "fixed_kit":ref["kit"],"archive_commit":"c7c132f4513e9b87575578536242d787c9d26813"}


def weight(fn,w):
    if fn!="exp":
        return t.weight(w)
    e=(w>>23)&255
    n=64 if 96<=e<=134 else 4
    q=(w&0x7fffff)//((1<<23)//n)
    z=math.ldexp(1.,e-127)/(3*math.sqrt(2))
    p=0. if e in (0,255) else (.9 if w&SIGN else .1)*(math.erfc(z*(1+q/n))-math.erfc(z*(1+(q+1)/n)))
    return p,1/(78*n) if 96<=e<=134 else 0.,1/(512*n)


def lane_word(f,w):
    v=w&(SIGN-1)
    if f=="tanh":
        return f,v+0x00800000
    return f+("-" if w&SIGN else "+"),v


def compute(s,rows):
    old,provenance=ref_grid()
    z=(HERE.parent/"footprint-budget/result.json").read_bytes()
    sizes=json.loads(z)["base_total_linked_bytes"]
    m={(r["lane"],int(r["common_raw_base"],16)):r for r in rows}
    parts={}
    successes={}
    for mode in ("oracle_full_domain","single_floor_whole_rows","free_extra_bit_whole_rows"):
        q={}
        scr={}
        for (ar,f),rr in old.items():
            bag=[]
            for w,c in rr.items():
                name,zz=lane_word(f,w)
                on=LO<=zz<HI
                if on and mode!="oracle_full_domain":
                    j=m[name,LO+((zz-LO)//N)*N]
                    attr="ordinary_joint_floor_veto" if mode=="single_floor_whole_rows" else "even_with_arbitrary_extra_bit_veto"
                    on=not j.get(attr,False)  # deliberately gift even the unstudied seams
                bag.append((w,weight(f,w),c,on))
            scr[ar,f]=bag
        parts[mode]=scr
        successes[mode]={f:{"eligible_unique_words":sum(x[3] for x in d),
                            "eligible_development_mass":[math.fsum(p[i] for _,p,_,h in d if h) for i in range(3)]}
                         for (a,f),d in scr.items() if a=="rv32im"}

    size_mult=math.prod((65536+8192)/(65536+c) for c in sizes.values())**.25

    def coef(d,k):
        for v in d.values():
            for i,f in enumerate((.55,.30,.05)):
                base=math.fsum(p[i]*old for _,p,old,_ in v)
                if k is None:
                    yield f/6,base,v,i
                else:
                    hit=math.fsum(p[i] for _,p,_,a in v if a)
                    miss=math.fsum(p[i]*(old+k) for _,p,old,a in v if not a)
                    yield f/6,base,hit,miss

    bounds={}
    for name,z0 in parts.items():
        b={}
        for extra in (0,2):
            q=list(coef(z0,extra))
            f=lambda c:size_mult*math.prod(((hit*c+miss)/base)**p for p,base,hit,miss in q)
            i,j=0.,100.
            assert f(j)>.90
            for _ in range(40):
                k=(i+j)/2
                if f(k)<=.90:i=k
                else:j=k
            b[f"miss_transfer_{extra}"]={"proxy_0_hit":f(0),"proxy_25_hit":f(25),
                                        "complete_uniform_hit_budget_at_0p90":i if f(0)<=.90 else None}
        p25=[]
        for p,base,z1,i in coef(z0,None):
            c=math.fsum(wt[i]*(min(old,25) if h else old) for _,wt,old,h in z1)
            p25.append((c/base)**p)
        b["free_choose_faster_at_hit_25"]=size_mult*math.prod(p25)
        bounds[name]=b
    return {"size_ref_sha256":SHA(z),"development_provenance":provenance,"8KiB_total_size_factor":size_mult,
            "selected_development_masses":successes,"conditional_results":bounds,
            "scope":"Fixed dev, lawfully upper-bounding coverage of a whole-row enabled 4/9/10 shape by "
                    "rejecting ONLY certified rows; gives every other row (even output seams) correctness. "
                    "On misses pays old same-word #50 plus stated transfer, keeps Hard unchanged. "
                    "Complete linked bytes on each target assumed 8192; 25 is an assumed full cost. "
                    "Not a bound on word-selective fallback, all representations, or official scores."}


def main():
    st=t.stamp();t0=perf_counter()
    b=(HERE/"screen.json").read_bytes()
    s=json.loads(b)
    d=compute(s,unpack("rectangle-rows.jsonl.gz",s["reference_ledger"]))
    d|={"start":st,"end":t.stamp(),"wall_seconds":perf_counter()-t0,
        "screen_sha256":SHA(b),"helper_sha256":SHA(FWD.read_bytes()),
        "driver_sha256":SHA((HERE/"budget.py").read_bytes())}
    dump("budget.json",d)
    print(json.dumps(d["conditional_results"],indent=2))


if __name__=="__main__":
    main()
