"""Independent positive-series audit and streamed natural-word census, no C probe."""
from collections import Counter
from fractions import Fraction as F
import gzip
import hashlib
import json
import math
import os
import platform
import struct
import sys
from time import perf_counter

from common import HERE,FWD,t,SHA,SIGN,M,XL,EY,Y0,A,B,H,U,P2,CUTS
from common import x,hx,dump

Q=1<<144


def up(n,d):
    return -(-n//d)


def positive(z):
    n,d=z.numerator,z.denominator
    assert 0<n<=4*d
    pl=ph=lo=hi=Q
    for k in range(1,113):
        pl=pl*n//(k*d)
        ph=up(ph*n,k*d)
        lo+=pl
        hi+=ph
    hi+=up(ph*n*114,113*(114*d-n))
    return lo,hi


def negative(z):
    l,h=positive(z)
    return Q*Q//h,up(Q*Q,l)


def all_points(s):
    d=s["adaptive_row"]
    cuts=d["cuts"]
    for name,p in CUTS:
        c=cuts[name]
        w=int(c["first_common_raw"],16)
        assert F(c["ratio"])==p
        assert positive(x(w-1))[1]<p*Q<positive(x(w))[0]
    lo,hi=map(lambda w:int(w,16),d["raw_common_half_open"])
    assert hi-lo==d["N"]

    def rne(i):
        l,h=negative(x(lo+i))
        p=(Q//2-U*h)//Q
        assert (Q//2-U*l)//Q==p
        return p

    for z in d["rows"]+[d["common_J"]]:
        for k in z["certifying_natural_words"]:
            i=k["offset"]
            l,h=negative(x(lo+i))
            fine=(Q-2*U*h)//Q-A*i
            assert (Q-2*U*l)//Q-A*i==fine==k["common_fine_J"]
            y=rne(i)
            assert k["q"]==i//B and k["k"]==i%B
            assert k["oriented_raw_rank"]==y and k["R_k"]==y-A*(i//B)
            assert k["correct_RNE"]==hx(Y0-y)
    cd=s["period_law"]
    for k,z in [(f"k{g['k']}",g) for g in d["rows"]]+[("shared_J",d["common_J"])]:
        for side,g in cd[k].items():
            size=z[f"{side}_raw_span"]
            s0=B if k=="shared_J" else 1
            for tag,r in g.items():
                p=int(tag)
                f=3*s0*H**(p-1)*F(size,2*p)**p
                assert f==F(r["lower_true_difference_for_every_repeatable_period"])>1<<(p-1)
    # A direct finite example for the 1st and 2nd cycle-drift contracts.
    stride=1<<17
    y=[rne(j*stride)-A*(j*stride//B) for j in range(4)]
    d2=y[2]-2*y[1]+y[0]
    d3=y[3]-3*y[2]+3*y[1]-y[0]
    assert not (d2==0 or d3==0)
    return lo,hi,{"aligned_natural_negative_words":[hx((lo+j*stride)|SIGN) for j in range(4)],
                  "raw_stride":stride,"oriented_sheared_ranks":y,"d2":d2,"d3":d3}


def census(s,lo,hi):
    d=s["adaptive_row"]
    n=hi-lo
    l,h=negative(x(lo))
    a,b=negative(H)
    prev=[None,None,None]
    dec=[False]*3
    hist=[Counter(),Counter(),Counter()]
    words=hashlib.sha256()
    fine=hashlib.sha256()
    xq=Q//2
    for i in range(n):
        y=(xq-U*h)//Q
        assert y==(xq-U*l)//Q
        j=(Q-2*U*h)//Q-A*i
        assert j==(Q-2*U*l)//Q-A*i
        q,k=i>>1,i&1
        u=y-A*q
        assert y==(A*i+j)>>1 and u==(A*k+j)>>1
        w=Y0-y
        assert w>>23==127+EY
        words.update(struct.pack("<I",w))
        fine.update(struct.pack("<i",j))
        for col,val in ((k,u),(2,j)):
            last=prev[col]
            if last is not None:
                d0=val-last
                assert -1<=d0<=1
                assert not (dec[col] and d0>0)
                hist[col][d0]+=1
                dec[col]|=d0<0
            prev[col]=val
        l,h=l*a//Q,up(h*b,Q)
    for row,c in zip(d["rows"]+[d["common_J"]],hist):
        assert (row["up_unit_events"],row["down_unit_events"],row["zero_steps"])==(c[1],c[-1],c[0])
        assert c[1]+c[-1]==row["events"]
    return {"words":n,"hist_minus_zero_plus":[[x[k] for k in (-1,0,1)] for x in hist],
            "RNE_word_stream_sha256_only":words.hexdigest(),"shared_fine_signed_stream_sha256_only":fine.hexdigest()}


def capacity(s):
    d=s["literal_volume_for_all_adaptive_widths"]["per_input_e"]
    n0=0
    for tag,v in d.items():
        e=int(tag)
        d0=1<<(12-e)
        k=(F(M)-F(1,4))*P2(2*(e-23))
        assert k*d0*d0<=2<k*(d0+1)**2
        assert (M+2*d0+1)//(2*d0+2)==v["min_literal_bytes_for_full_input_binade_per_sign"]
        n0+=v["min_literal_bytes_for_full_input_binade_per_sign"]
    assert 2*n0==s["literal_volume_for_all_adaptive_widths"]["both_exp_signs_full_e_minus5_to_2"]>8192
    return n0


def weight(w):
    e=(w>>23)&255
    cells=64 if 96<=e<=134 else 4
    j=(w&0x7fffff)//(M//cells)
    v=math.ldexp(1.,e-127)/(3*math.sqrt(2))
    p=0. if e in (0,255) else (.9 if w&SIGN else .1)*(math.erfc(v*(1+j/cells))-math.erfc(v*(1+(j+1)/cells)))
    return p,1/(78*cells) if 96<=e<=134 else 0.,1/(512*cells)


def budget(lo,hi):
    g=t.HISTORY.read_bytes()
    m=t.HISTORY.with_suffix("").with_suffix(".json").read_bytes()
    doc=json.loads(m)
    assert doc["scope"]=="custom diagnostic only; no score corpus, hard or seed; optimistic score proxy hard 1, size 0"
    assert SHA(g)==doc["raw_sha256"]==t.HASH["history"] and doc["source_sha256"]["50"]==t.HASH["#50"]
    bank={a:{} for a in t.ARCH}
    for line in gzip.decompress(g).splitlines():
        ar,f,w,y,c=json.loads(line)
        if f=="exp":
            bank[ar][int(w,16)]=c["50"]
    assert all(len(d)==6728 for d in bank.values()) and bank["rv32im"].keys()==bank["thumbv6m"].keys()
    p=(HERE.parent/"footprint-budget/result.json").read_bytes()
    sizes=json.loads(p)["base_total_linked_bytes"]
    fac=math.prod((65536+8192)/(65536+s) for s in sizes.values())**.25
    scopes={"one_adaptive_negative_exp_row":lambda w:(lo|SIGN)<=w<(hi|SIGN),
            "every_exp_input_e_minus5_to_2_both_signs":lambda w:0x3d000000<=(w&(SIGN-1))<0x41000000}
    hit={}
    for name,test in scopes.items():
        tabs=[]
        for ar,rows in bank.items():
            for a,exp in enumerate((.55,.30,.05)):
                u=[(weight(w)[a],c,test(w)) for w,c in rows.items()]
                base=math.fsum(m*k for m,k,_ in u)
                assert abs(base-doc["targets"][ar]["lanes"]["exp"]["per_source"]["50"][a])<1e-10
                tabs.append((exp/6,base,math.fsum(m for m,_,on in u if on),
                             math.fsum(m*c for m,c,on in u if not on),
                             math.fsum(m for m,_,on in u if not on)))
        d={}
        for tax in (0,2):
            proxy=lambda k:fac*math.prod(((on*k+cold+tax*p)/base)**p0 for p0,base,on,cold,p in tabs)
            z,v=0.,100.
            for i in range(44):
                m0=(z+v)/2
                if proxy(m0)<=.90:z=m0
                else:v=m0
            d[tax]={"proxy_at_0":proxy(0),"proxy_at_25":proxy(25),
                    "complete_hit_instruction_budget_at_0p90":z if proxy(0)<=.9 else None}
        hit[name]={"fixed_development_unique_words_in_domain":sum(test(w) for w in bank["rv32im"]),
                   "typical_weight":tabs[0][2],"payment_scenarios":d}
    return {"scope":"8 KiB whole link, all in selected exp domain hit without fallback, "
                    "outside pays same old #50 plus transfer 0 or 2, two other functions and Hard held; not actual costs.",
            "dev_sha256":SHA(g),"dev_meta_sha256":SHA(m),"size_receipt_sha256":SHA(p),
            "reference_commit":"c7c132f4513e9b87575578536242d787c9d26813","kit":doc["kit"],
            "proxies":hit}


def main():
    t0=perf_counter();st=t.stamp()
    w=(HERE/"screen.json").read_bytes()
    d=json.loads(w)
    for n,b in d["sources_sha256"].items():
        assert SHA((HERE/n).read_bytes())==b
    l,h,z=all_points(d)
    n=capacity(d)
    c=census(d,l,h)
    v=budget(l,h)
    r={"start":st,"end":t.stamp(),"wall_seconds":perf_counter()-t0,"screen_sha256":SHA(w),
       "driver_sha256":SHA((HERE/"audit.py").read_bytes()),"helper_sha256":SHA(FWD.read_bytes()),
       "curvature_capacity_per_exp_sign_literal_bytes":n,"fixed_stride_natural_period_counterexample":z,
       "independent_positive_series_and_stream_census":c,"budget":v,
       "environment":{"platform":platform.platform(),"cpu":os.getenv("PROCESSOR_IDENTIFIER"),"python":sys.version},
       "scope":"Directed positive rational series and integer recurrence, no raw tail table, "
               "no production C, official exact-c, target instructions, or observed fallback cost."}
    dump("audit.json",r)
    print(c)
    print(z)
    print(json.dumps(v["proxies"],indent=2))


if __name__=="__main__":
    main()
