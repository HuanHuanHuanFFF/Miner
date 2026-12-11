"""Independent directed positive series, raw witnesses, and fixed development budget."""
from collections import Counter
from contextlib import ExitStack
from fractions import Fraction as F
from functools import lru_cache
import gzip
import json
import math
import os
from pathlib import Path
import platform
import subprocess as sp
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

from common import HERE,FWD,t,SHA,LO,HI,B,L,G,N,CELL,SIGN,BASE,EPS,P2
from common import hx,e_in,x_at,e_real,ib,add,sub,sm,mul,div,ab,lerp,ri,touch,word,phase_grid_dist,unarchive,dump

S=1<<320


def up(n,d):
    return -(-n//d)


@lru_cache(None)
def enclosure(z):
    # Exact positive Taylor recurrence with outward integer rounding;
    # after term 160, consecutive ratios in the remainder are <= |z|/162.
    n,d=abs(z).numerator,abs(z).denominator
    assert n<=8*d
    a=b=L0=H0=S
    for i in range(1,161):
        a=a*n//(i*d)
        b=up(b*n,i*d)
        L0+=a
        H0+=b
    H0+=up(b*n*162,161*(162*d-n))
    if z<0:
        return F(S,H0),F(S,L0)
    return F(L0,S),F(H0,S)


def labels(w,j):
    return enclosure(x_at(w,j))


def audit_geometry(s):
    rows=unarchive("wide-geometry.jsonl.gz",s["ledger"])
    assert len(rows)==1024
    counts=Counter()
    for r,w in zip(rows,(a|b for b in (0,SIGN) for a in range(LO,HI,N))):
        assert r["base"]==hx(w) and r["e"]==e_in(w)
        es=[]
        for j in (0,N):
            x,y=labels(w,j)
            e=e_real(x)
            assert e==e_real(y)
            es.append(e)
        assert es==r["end_binades"]
        counts["rows"]+=1
        if es[0]!=es[1]:
            assert r["seam"]
            counts["seam"]+=1
            continue
        assert not r["seam"]
        f=[sm(P2(23-es[0]),labels(w,i*N//8)) for i in (0,1,2,4,5,6)]
        a,b=(sub(f[i+1],lerp(f[i],f[i+2],F(1,2))) for i in (0,3))
        I=ab(sub(a,b))
        assert touch(I,tuple(map(F,r["level2_surplus_spread_ulp"])))
        for tag,k,q in (("veto_any_uniform_RNE","stationary_full_RNE_veto",F(4)),
                        ("veto_forward_budget","stationary_forward_1p16_veto",4*EPS)):
            assert (I[0]>q or I[1]<q) and r[k]==(I[0]>q)
            counts[tag]+=I[0]>q
    assert counts==Counter(s["wide_totals"])

    # Exhaust the fixed masks on the actual raw field, independent of exp.
    for l in range(L):
        M=N>>l
        for r in range(N):
            v=r%M
            b=v//(M//2)
            q=(v^((M-1)*b))
            assert q+b==min(v,M-v)
            assert 2*q+1==min(2*v+1,2*M-2*v-1)
    return counts,N*L


def audit_grouping():
    count=0
    for e in range(-5,3):
        for sgn in (-1,1):
            d=sgn*P2(e-6-L)
            gamma=enclosure(d)
            a=[enclosure(d*(i<<5)) for i in range(16)]
            b=[enclosure(d*i) for i in range(32)]
            for q in range(1<<L):
                grouped=mul(a[q>>5],b[q&31])
                real=enclosure(d*q)
                assert touch(grouped,real)
                right=enclosure(d*(q+1))
                for z in (F(0),F(1,256),F(255,256)):
                    assert touch(mul(grouped,lerp(ib(1),gamma,z)),lerp(real,right,z))
                    count+=1
    return count


def model(j):
    val=lambda i:sm(P2(29),labels(BASE,i))
    a=val(0)
    y=val(j)
    left=(j//CELL)*CELL
    coarse=lerp(a,val(N),F(j,N))
    fine=lerp(val(left),val(left+CELL),F(j-left,CELL))
    th=div(sub(coarse,fine),a)
    return a,y,coarse,fine,th


def natural(s):
    w=s["witnesses"]
    v=lambda i:sm(P2(29),labels(BASE,i))
    oracle={}
    raw=w["stationary_level2"]["two_panels_raw"]
    for z,y in zip(raw,w["stationary_level2"]["true_RNE"]):
        assert word(v(int(z,16)-BASE))==y
        oracle[z]=y
    for tag,style in (("finite_tail_needs_RNE_guard","fine"),
                      ("one_ULP_surplus_rounding_unsound_even_at_knot","RN"),
                      ("bare_XOR_drops_needed_one","no_increment")):
        data=w[tag]
        j=data["j"]
        a,y,c,i9,_=model(j)
        assert word(y)==data["true"] and word(i9)==data["ideal_fold_RNE"]
        assert data["input"]==hx(BASE+j)
        if style=="fine":
            bad=i9
        else:
            bad=c
            for k in range(L):
                P=N>>k
                b,r=divmod(j,P)
                l=b*P
                mask=min(r,P-r)-(style=="no_increment" and 2*r>=P)
                d=sub(v(l+P//2),lerp(v(l),v(l+P),F(1,2)))
                bad=add(bad,sm(F(2*mask,P),ib(ri(d)) if style=="RN" else d))
        assert word(bad)==data["bad"]!=data["true"]
        assert touch(sub(bad,y),tuple(map(F,data["bad_approx_minus_true_ulp"])))
        oracle[data["input"]]=data["true"]

    g=w["group_fold_single_u32_product"]
    a,y,c,i9,th=model(N//2)
    assert sub(c,y)[0]>4097
    assert g["q_at_most"]==19 and P2(32-20)==4096
    for j,key,l,h in ((1,"any_k_le_25",F(14,100),F(15,100)),(64,"any_full_width_m_ge_2p23",F(9),F(10))):
        _,y,c,_,_=model(j)
        x,z=sub(c,y)
        assert l<x<=z<h and touch((x,z),tuple(map(F,g[key]["true_defect_ulp"])))
        oracle[hx(BASE+j)]=word(y)
    s0=g["p_le_14_k_ge_26"]
    a,y,c,i9,th=model(int(s0["input"],16)-BASE)
    assert phase_grid_dist(a,F(512))[0]>173
    assert th[0]>F(9,20000) and phase_grid_dist(th,P2(-26))[1]<P2(-32)
    assert 0<sub(i9,y)[0]<=sub(i9,y)[1]<F(1,256)
    assert 173*F(9,20000)-F(2,256)>EPS
    oracle[s0["input"]]=word(y)
    s1=g["p15_or16_k26"]
    a,y,c,_,_=model(int(s1["input"],16)-BASE)
    for p in (15,16):
        m=ri(sm(P2(p-23),a))
        lattice=m*P2(23-p-26)
        d0=phase_grid_dist(sub(c,y),lattice)
        assert m==s1["distance"][str(p)]["m"] and d0[0]>EPS
    oracle[s1["input"]]=word(y)
    for name in ("p15_k27_forward","p15_k27_finite_RNE"):
        s2=g[name]
        a,y,c,_,th=model(int(s2["input"],16)-BASE)
        m,n=ri(sm(P2(-8),a)),ri(sm(P2(27),th))
        assert m==s2["m"] and n==s2["n"] and m*n<1<<32
        v0=sub(c,ib(m*n*P2(-19)))
        if name.endswith("forward"):
            assert ab(sub(v0,y))[0]>EPS
        else:
            assert word(y)==s2["true"] and word(v0)==s2["bad"]!=s2["true"]
        oracle[s2["input"]]=word(y)

    for fn in ("eik.h","template.c"):
        assert SHA((t.RUNTIME/fn).read_bytes())==t.HASH[fn]
    with TemporaryDirectory(prefix=".tent-oracle-",dir=HERE) as td,ExitStack() as cl:
        dll=t.compile_dll(Path(td),t.RUNTIME/"template.c","exact")
        cl.callback(t.release,dll)
        f=t.unary(dll,"eik_exp")
        assert all(hx(f(int(k,16)))==v for k,v in oracle.items())
    return {"independent_exact_c_words":oracle,"fixed_reference_sha256":t.HASH["template.c"],
            "fixed_header_sha256":t.HASH["eik.h"]}


def weight(w):
    e=(w>>23)&255
    n=64 if 96<=e<=134 else 4
    i=(w&0x7fffff)//((1<<23)//n)
    s=math.ldexp(1.,e-127)/(3*math.sqrt(2))
    typ=0. if e in (0,255) else (.9 if w&SIGN else .1)*(math.erfc(s*(1+i/n))-math.erfc(s*(1+(i+1)/n)))
    return typ,1/(78*n) if 96<=e<=134 else 0.,1/(512*n)


def budget():
    gz=t.HISTORY.read_bytes()
    m=t.HISTORY.with_suffix("").with_suffix(".json").read_bytes()
    ref=json.loads(m)
    assert ref["scope"]=="custom diagnostic only; no score corpus, hard or seed; optimistic score proxy hard 1, size 0"
    assert SHA(gz)==ref["raw_sha256"]==t.HASH["history"] and ref["source_sha256"]["50"]==t.HASH["#50"]
    cost={a:{} for a in t.ARCH}
    for line in gzip.decompress(gz).splitlines():
        a,f,w,y,c=json.loads(line)
        if f=="exp":
            cost[a][int(w,16)]=c["50"]
    assert all(len(r)==6728 for r in cost.values()) and cost["rv32im"].keys()==cost["thumbv6m"].keys()
    box=[]
    for a,rows in cost.items():
        mean0=ref["targets"][a]["lanes"]["exp"]["per_source"]["50"]
        for k,p in enumerate((.55,.30,.05)):
            mass=[];i0=[];i1=[];o=[]
            for w,x in rows.items():
                m0=weight(w)[k]
                i0.append(m0*x)
                if LO<=(w&(SIGN-1))<HI:
                    mass.append(m0)
                else:
                    i1.append(m0*x)
                    o.append(m0)
            c0=math.fsum(i0)
            assert abs(c0-mean0[k])<1e-10
            box.append((p,c0,math.fsum(mass),math.fsum(i1),math.fsum(o)))
    b=(HERE.parent/"footprint-budget/result.json").read_bytes()
    sizes=json.loads(b)["base_total_linked_bytes"]

    def rne_allow(sz,ext):
        s=math.prod((sz+65536)/(a+65536) for a in sizes.values())**.25
        def pp(c):
            return s*math.prod(((inside*c+outside+ext*m)/base)**(p/6) for p,base,inside,outside,m in box)
        if pp(0)>.9:
            return None
        lo,hi=0.,100.
        for i in range(42):
            mid=(lo+hi)/2
            if pp(mid)<=.9:lo=mid
            else:hi=mid
        return lo

    return {"scope":"Exp only, all dealt with correctly in eight input binades for both signs, "
                    "all three functions' costs otherwise unchanged, no fallback assumed inside. "
                    "Extra outside dispatch priced for exp, no changes to Hard. Conditional only.",
            "uniform_COMPLETE_domain_instruction_budget_at_0p90":{
                f"{z}B_outside_{o}":rne_allow(z,o) for z,o in ((8192,2),(12288,2))},
            "old_dev_sha256":SHA(gz),"meta_sha256":SHA(m),"footprint_sha256":SHA(b),
            "fixed_kit":ref["kit"],"archive_commit":"c7c132f4513e9b87575578536242d787c9d26813"}


def main():
    start=t.stamp();now=perf_counter()
    p=(HERE/"screen.json").read_bytes()
    s=json.loads(p)
    for n,k in s["sources_sha256"].items():
        assert SHA((HERE/n).read_bytes())==k
    wide,xor=audit_geometry(s)
    group=audit_grouping()
    live=natural(s)
    costs=budget()
    d={"start":start,"end":t.stamp(),"wall_seconds":perf_counter()-now,
       "driver_sha256":SHA((HERE/"audit.py").read_bytes()),"reference_helper_sha256":SHA(FWD.read_bytes()),
       "screen_sha256":SHA(p),"complete_row_counts":wide,"raw_xor_and_half_lattice_rechecks":xor,
       "factored_group_interpolation_sanity_checks":group,"finite_witnesses":live,"budget":costs,
       "environment":{"platform":platform.platform(),"cpu":os.getenv("PROCESSOR_IDENTIFIER"),
                      "python":sys.version,"gcc":sp.check_output([os.getenv("CC","gcc"),"--version"],text=True).splitlines()[0]},
       "scope":"Independent directed positive series and analytic shape audit. Fixed host exact-c on listed witnesses "
               "only. No candidate C, ISA / fallback cost, official data gate or score."}
    dump("audit.json",d)
    print(wide,xor,group)
    print(live)
    print(costs)


if __name__=="__main__":
    main()
