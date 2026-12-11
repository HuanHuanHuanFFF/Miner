"""Exact-interval diagnostics on the fixed development trace, phases kept separate."""
from collections import Counter,defaultdict
from fractions import Fraction as F
import gzip
import json
import math
from time import perf_counter

from common import HERE,FWD,t,SHA,LO,HI,N,L,SIGN,FNS,P2
from common import hx,z,br,expbox,ds,outputs,odM,pair_result,decode,fold,cubic_bound,dump


def qualified(A,rad,M,low):
    H=fold(A,M,low)
    W=cubic_bound(A,rad,M,low)
    return (1 if H>0 else -1) if abs(H)>W else 0


def test(rows,w0,fn,exp=expbox):
    mag=w0&(SIGN-1)
    f="T" if fn=="tanh" else "D" if w0&SIGN else "S"
    w=mag+(L if f=="T" else 0)
    if not LO<=w<HI:
        return None
    k=(w-LO)//N
    r=rows[k]
    base=LO+k*N
    assert r["base_zword"]==hx(base)
    data=r["geometry_by_output"][f]
    A,a=decode(r["packed_A_then_S"][0])
    S,b=decode(r["packed_A_then_S"][1])
    dx=z(w)-z(base+N//2)
    raw_y,ans=pair_result(outputs(ds(exp(z(w))),f))
    def check(x):
        med=(br(x)+br(x+1))/2
        p=qualified(A,a,odM(med,f),dx/2)
        if p:
            assert x+((p>0)==(f=="D"))==ans
        return bool(p)
    gift=check(raw_y)
    P=A-S*dx
    v=P if f=="D" else 1-P if f=="S" else 1-2*P
    B=F(r["D_curvature_upper_for_entire_row"])
    E=(a+b*abs(dx)+B*dx*dx/2)*(2 if f=="T" else 1)
    e=data["e_y_if_clean"]
    x0=nominal=cert=hard=False
    if e is not None:
        k=floor_positive(v*P2(23-e))
        c0=(126+e)<<23
        if L<=k<2*L-1:
            x0=c0+k
            nominal=x0<=ans<=x0+1
            # The two ACTUAL outer half-cells, even at the first normal word
            # (where the lower width is halved).
            cert=(br(x0-1)+br(x0))/2 < v-E <= v+E < (br(x0+1)+br(x0+2))/2
            assert not cert or nominal
            hard=cert and check(x0)
    return {"function":fn,"raw_input":hx(w0),"chart":f,"zword":hx(w),"exact_RNE_magnitude":hx(ans),
            "true_lower_neighbor_gift":hx(raw_y),"with_true_pair_certified_polarity":gift,
            "raw_affine_nominal_lower_if_same_binade":hx(x0) if x0 else None,
            "nominal_contains_RNE":nominal,"raw_legally_certified_pair":cert,
            "raw_pair_and_polarity_both_certified":hard}


def floor_positive(x):
    return x//1


def price(grid,diag):
    meta=(HERE.parent/"footprint-budget/result.json").read_bytes()
    prior=json.loads(meta)["base_total_linked_bytes"]
    mult=math.prod((1+8192/65536)/(1+sz/65536) for sz in prior.values())**.25
    options={}
    modes=("full_domain_all_hit_gift","oracle_pair_with_certified_polarity","raw_pair_and_polarity_both_certified")
    for name in modes:
        pools=[]
        for (arch,fn),bag in grid.items():
            for i,g in enumerate((.55,.30,.05)):
                a,b,c,d,h0=0.,0.,0.,0.,0.
                for x,(_,cost) in bag.items():
                    p=t.weight(x)[i]
                    a+=p*cost
                    fix=diag.get((fn,x))
                    if fix is None:
                        b+=p*(cost+2)
                    else:
                        if name==modes[0]:
                            hit=True
                        elif name==modes[1]:
                            hit=fix["with_true_pair_certified_polarity"]
                        else:
                            hit=fix[name]
                        if hit:
                            c+=p
                        else:
                            d+=p*cost
                            h0+=p
                pools.append((a,b,c,d,h0,g/6))
        for paid in (False,True):
            def curve(q):
                return mult*math.prod(((base+miss+(h+(r if paid else 0))*q)/old)**p
                                      for old,base,h,miss,r,p in pools)
            lo,hi=0.,100.
            assert curve(hi)>.9
            for j in range(42):
                x=(lo+hi)*.5
                if curve(x)<=.9:lo=x
                else:hi=x
            options.setdefault(name,{})["paid_inside_misses" if paid else "free_inside_miss_transfer"]={
                "ratio_at_0":curve(0.),"ratio_at_25":curve(25.),
                "complete_instruction_budget_at_0p90":lo if curve(0)<=.9 else None}
    return {"footprint_receipt_sha256":SHA(meta),"ratios":options,
            "scope":"8 KiB whole link, 2 extra outside instructions, misses use same-word old #50 baseline. "
                    "Attempt tax Q charged either in every in-scope or only certified calls (free routing); "
                    "no extra cost tacked on for last transfer or replacement fallback. Exp and Hard held. "
                    "Assumed candidate cost, not measured and not an architecture-wide bound."}


def main():
    st=t.stamp();m=perf_counter()
    b=(HERE/"screen.json").read_bytes()
    s=json.loads(b)
    g=t.HISTORY.read_bytes()
    e=t.HISTORY.with_suffix("").with_suffix(".json").read_bytes()
    md=json.loads(e)
    assert md["scope"]=="custom diagnostic only; no score corpus, hard or seed; optimistic score proxy hard 1, size 0"
    assert SHA(g)==md["raw_sha256"]==t.HASH["history"]
    grid=t.history()
    diag={}
    counts=defaultdict(Counter)
    for f in ("tanh","sigmoid"):
        for w,(y,_) in grid["rv32im",f].items():
            assert y==grid["thumbv6m",f][w][0]
            d=test(s["rows"],w,f)
            if d:
                want=y&(SIGN-1) if f=="tanh" else y
                assert d["exact_RNE_magnitude"]==hx(want)
                diag[f,w]=d
                c=counts[d["chart"]]
                c["in_scope"]+=1
                for k in ("with_true_pair_certified_polarity","nominal_contains_RNE","raw_legally_certified_pair",
                          "raw_pair_and_polarity_both_certified"):
                    c[k]+=bool(d[k])
    b0="".join(json.dumps(x,separators=(",",":"))+"\n" for x in diag.values()).encode("ascii")
    g0=gzip.compress(b0,mtime=0)
    (HERE/"dev-trace.jsonl.gz").write_bytes(g0)
    C=price(grid,diag)
    ret={"start":st,"end":t.stamp(),"wall_seconds":perf_counter()-m,"driver_sha256":SHA((HERE/"dev.py").read_bytes()),
         "screen_sha256":SHA(b),"helper_sha256":SHA(FWD.read_bytes()),"fixed_reference_dev_gzip_sha256":SHA(g),
         "fixed_reference_dev_metadata_sha256":SHA(e),"fixed_reference_kit":md["kit"],
         "fixed_reference_archive_commit":"c7c132f4513e9b87575578536242d787c9d26813",
         "counts":counts,"conditional_budget":C,"trace_binding":{"rows":len(diag),"raw_sha256":SHA(b0),"gzip_sha256":SHA(g0)}}
    dump("dev.json",ret)
    print(dict(counts))
    print(json.dumps(C,indent=2))


if __name__=="__main__":
    main()
