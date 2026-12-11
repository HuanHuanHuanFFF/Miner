"""Complete natural tiles, finite collisions, seam/tail and actual lazy rates.

The linked C is an oracle collector. Neither a production kernel nor a
free-anchor target cost is fabricated from this diagnostic.
"""
from collections import Counter
from contextlib import ExitStack
from fractions import Fraction as F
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

from common import HERE,FWD,t,SHA,hx,U,PTR,M,SIGN,LO,HI,SPANS,SELECT,build
from proof import unword,word,cut,analytic_check,proj


def gzip_archive(name,raw,n):
    f=gzip.compress(raw,mtime=0)
    (HERE/name).write_bytes(f)
    return {"rows":n,"raw_sha256":SHA(raw),"gzip_sha256":SHA(f)}


def tile_rows(lib,cut_z):
    f=lib.exact_common_z
    f.argtypes,f.restype=[U,U,PTR],None
    ret={}
    payload=[]
    found=[]
    for c,base,n in SPANS:
        assert (base<cut_z and base+n<=cut_z) if c=="T" else base>=cut_z
        buf=(U*(3*n))()
        f(base,n,buf)
        by={fn:Counter() for fn in SELECT}
        collisions={}
        prev=None
        ai=0 if c=="T" else 2
        rep=multi=0
        for j in range(n):
            w=base+j
            seq=buf[3*j:3*j+3]
            a=seq[ai]
            asks=0
            if prev:
                ap,sv=prev
                assert (a>=ap) if c=="T" else (a<=ap)
                rep+=a==ap
            for i,fn in enumerate(SELECT):
                g,k=proj(c,a,fn)
                asks+=k
                if k:
                    g0=proj(c,a,fn,-1)[0]
                    g1=proj(c,a,fn,+1)[0]
                    assert abs(g1-g0)==1 and seq[i] in (g0,g1)
                else:
                    assert g==seq[i],(c,hx(w),fn,hx(a),hx(g),hx(seq[i]))
                by[fn]["midpoint_requests"]+=k
                by[fn]["ordinary_second_RNE_differences"]+=g!=seq[i]
                if prev and ap==a and sv[i]!=seq[i]:
                    assert k
                    by[fn]["adjacent_equal_anchor_different_projection"]+=1
                    if fn not in collisions:
                        pair=[]
                        for x,rr in ((w-1,sv),(w,seq)):
                            av,side,corr=analytic_check(unword(x),c)
                            assert av==a and tuple(rr)==corr
                            pair.append({"z":hx(x),"anchor_direction":side,"T_plus_minus":list(map(hx,rr))})
                        assert pair[0]["anchor_direction"]==-pair[1]["anchor_direction"]!=0
                        collisions[fn]={"target":fn,"chart":c,"anchor":hx(a),"packets":pair}
            assert asks<=1
            multi+=bool(asks)
            prev=a,seq
        assert len(collisions)==2
        found.extend(collisions.values())
        payload.append(bytes(buf))
        ret[c]={"base_zword":hx(base),"n":n,"projection_counts":by,
                "any_midpoint_request":multi,"equal_anchor_adjacent_pairs":rep,
                "first_collision_by_projected_fn":collisions,
                "raw_T_plus_minus_le_sha256":SHA(payload[-1])}
    return ret,found,gzip_archive("full-spans-T-plus-minus.u32le.gz",b"".join(payload),
                                 sum(n for _,_,n in SPANS))


def native_functions(lib):
    return t.unary(lib,"eik_tanh"),t.unary(lib,"eik_sigmoid")


def direct(tn,si,w):
    assert M<=w<0x7f800000
    return tn(w-M),si(w),si(w|SIGN)


def seams(lib,cut_z):
    tn,si=native_functions(lib)
    wants=[F(5,3),F(3),F(7),F((1<<25)-1),F((1<<26)-1),
           F((1<<126)-1),F((1<<149)-1),F((1<<150)-1)]
    limits=[cut(a) for a in wants]
    zwords={0,1,2,3,0x7ffffe,0x7fffff,0x800000,0x800001,0x800002,
            0x00fffffe,0x00ffffff,0x01000000,0x01000001}
    for v in limits:
        zwords.update(range(v-3,v+4))
    rows=[]
    n=0
    for w in sorted(zwords):
        ch="T" if w<cut_z else "D"
        a,s,y=analytic_check(unword(w),ch)
        assert (si(w),si(w|SIGN))==y[1:]
        n+=2
        half=unword(w)/2
        xr=word(half)
        fit=unword(xr)==half
        if fit:
            assert tn(xr)==y[0] and tn(xr|SIGN)==(y[0]|SIGN)
            n+=2
        rows.append({"z":hx(w),"chart":ch,"anchor":hx(a),"side":s,
                     "outputs_T_plus_minus":list(map(hx,y)),"tanh_input_exactly_representable":fit,
                     "needs":{f:proj(ch,a,f)[1] for f in SELECT}})
    # The real chart overlap of *word* values is not a self-describing ABI.
    # Find the first cross-chart collision in a short fixed D prefix and the
    # nearby T inverse, with a side determined independently of the projections.
    cross=None
    for w in range(SPANS[1][1],SPANS[1][1]+16):
        a,sg,d=analytic_check(unword(w),"D")
        A=unword(a)
        x=cut((1+A)/(1-A))
        for u in (x-1,x,x+1):
            b,ss,y=analytic_check(unword(u),"T")
            if (a,sg)==(b,ss):
                assert u<cut_z<w and y!=d
                assert direct(tn,si,u)==y and direct(tn,si,w)==d
                n+=6
                cross={"identical_anchor":hx(a),"identical_side":sg,
                       "T_chart":{"z":hx(u),"out":list(map(hx,y))},
                       "D_chart":{"z":hx(w),"out":list(map(hx,d))}}
                break
        if cross:
            break
    # Negative zero and tiny negative T were actually called in the rows.
    assert tn(SIGN)==SIGN and si(SIGN)==0x3f000000
    return {"cut_word_inputs":list(map(hx,limits)),"native_cell_boundary_words":rows,
            "pinned_exact_c_calls":n+2,"chart_tag_collision":cross}


def side_profile(lib,cut_z):
    raw=t.HISTORY.with_suffix("").with_suffix(".json").read_bytes()
    meta=json.loads(raw)
    assert meta["scope"]=="custom diagnostic only; no score corpus, hard or seed; optimistic score proxy hard 1, size 0"
    old=t.history()
    refs={"tanh":t.unary(lib,"eik_tanh"),"sigmoid":t.unary(lib,"eik_sigmoid")}
    cache={}
    for f in ("tanh","sigmoid"):
        for w,(v,_) in old["rv32im",f].items():
            zz=(w&(SIGN-1))+(M if f=="tanh" else 0)
            if not LO<=zz<HI:
                continue
            ch="T" if zz<cut_z else "D"
            n="tanh" if f=="tanh" else "minus" if w&SIGN else "plus"
            a=refs["tanh"](zz-M) if ch=="T" else refs["sigmoid"](zz|SIGN)
            out=refs[f](w)
            assert out==v
            out=out&(SIGN-1) if f=="tanh" else out
            g,k=proj(ch,a,n)
            if not k:assert g==out
            else:assert out in {proj(ch,a,n,x)[0] for x in (-1,1)}
            cache[f,w]=(n,zz,ch,a,k,g,out)
    data={}
    witness={}
    for f in ("tanh","sigmoid+","sigmoid-"):
        stats=[0.]*3;asks=[0.]*3;chg=[0.]*3; counts=Counter()
        for (fn,w),(n,z,c,a,k,g,y) in cache.items():
            tag=fn+("-" if w&SIGN else "+") if fn=="sigmoid" else fn
            if f!=tag:continue
            counts["words"]+=1
            counts["asks"]+=k
            counts["bad_ordinary"]+=y!=g
            for i,p in enumerate(t.weight(w)):
                stats[i]+=p
                asks[i]+=k*p
                chg[i]+=(g!=y)*p
            if c=="D" and z>=0x40000000 and g!=y and tag not in witness:
                a0,s,yy=analytic_check(unword(z),c)
                assert a0==a and yy[SELECT.index(n)]==y
                witness[tag]={"raw_input":hx(w),"z":hx(z),"anchor":hx(a),"side":s,
                              "actual":hx(y),"ordinary":hx(g)}
        data[f]={"unweighted":counts,"group_mass_of_domain":stats,
                 "within_domain_fraction_asking": [n/a for n,a in zip(asks,stats)],
                 "within_domain_fraction_wrong_without_side":[n/a for n,a in zip(chg,stats)]}

    p=(HERE.parent/"footprint-budget/result.json").read_bytes()
    bins={}
    for (ar,fn),ws in old.items():
        u,v,w,b,s=[([0.]*3) for _ in range(5)]
        for x,(_,old_n) in ws.items():
            use=(fn,x) in cache
            k=cache[fn,x][4] if use else False
            for i,a in enumerate(t.weight(x)):
                u[i]+=a*old_n
                if use:v[i]+=a; s[i]+=a*k
                else:w[i]+=a*old_n; b[i]+=a
        bins[ar,fn]=u,v,w,b,s
    old_size=json.loads(p)["base_total_linked_bytes"]

    def price(c0,side_cost,outside,size):
        accum=0.0
        for base,d,other,m,ask in bins.values():
            for b,k,v,u,w,x in zip((.55,.30,.05),base,d,other,m,ask):
                accum+=b*math.log((c0*v+u+outside*w+side_cost*x)/k)
        size_mult=math.prod((1+size/65536)/(1+u/65536) for u in old_size.values())**.25
        return size_mult*math.exp(accum/6)

    scenarios={}
    for z,ext in ((0,0),(8192,0),(8192,2)):
        cs={}
        for extra in (0,8,16):
            a,b=1.,100.
            for _ in range(42):
                m=(a+b)/2
                if price(m,extra,ext,z)<=.90:a=m
                else:b=m
            cs[extra]=a
        scenarios[f"{z}B_outside_{ext}"]=cs
    trace="".join(json.dumps([f,hx(w),n,hx(z),c,hx(a),k,hx(g),hx(y)],separators=(",",":"))+"\n"
                  for (f,w),(n,z,c,a,k,g,y) in sorted(cache.items())).encode("ascii")
    return {"grid_sha256":t.HASH["history"],"meta_sha256":SHA(raw),
            "old_trace_repo_commit":"c7c132f4513e9b87575578536242d787c9d26813",
            "fixed_kit":meta["kit"],"size_model_sha256":SHA(p),"requests_by_lane":data,
            "exact_c_and_history_common_word_checks":len(cache),
            "z_ge_2_unique_anchor_wrong_naive_witness":witness,
            "uniform_base_instruction_allowance_by_conditional_direction_extra":scenarios,
            "proxy_scope":"exp/Hard/tails held, all in-domain correct, no reroutes; base cost includes real "
                          "producer, chart+sign and projection, plus direction extra only when requested. "
                          "Conditional scenario, not measured or official.",
            "trace":gzip_archive("direction-dev.jsonl.gz",trace,len(cache))}


def main():
    st=t.stamp();tick=perf_counter()
    doc=(HERE/"proof.json").read_bytes()
    p=json.loads(doc)
    for f,h in p["source_sha256"].items():
        assert SHA((HERE/f).read_bytes())==h
    cut_z=int(p["cut_z_raw_first_D"],16)
    with TemporaryDirectory(prefix=".nrs-census-",dir=HERE) as td,ExitStack() as stack:
        c=build(Path(td));stack.callback(t.release,c)
        q,cols,g=tile_rows(c,cut_z)
        boundary=seams(c,cut_z)
        budget=side_profile(c,cut_z)
    ti=t.stamp()
    r={"start":st,"end":ti,"wall_seconds":perf_counter()-tick,"proof_sha256":SHA(doc),
       "fixed_exact_c":t.HASH["template.c"],"fixed_eik_h":t.HASH["eik.h"],"helper_sha256":SHA(FWD.read_bytes()),
       "sources_sha256":{n:SHA((HERE/n).read_bytes()) for n in ("census.py","census.c")},
       "environment":{"platform":platform.platform(),"cpu":os.getenv("PROCESSOR_IDENTIFIER"),
                      "python":sys.version,"gcc":sp.check_output([os.getenv("CC","gcc"),"--version"],text=True).splitlines()[0]},
       "complete_natural_tiles":q,"first_collision_by_graph":cols,"raw_natural_triples":g,"boundaries":boundary,
       "development_side_profile":budget,"scope":"C11 host reference collector and exact-rational proof. No candidate C, "
                   "target instruction counts, actual side evaluator, producer, or fallback are claimed."}
    (HERE/"census.json").write_bytes((json.dumps(r,indent=2)+"\n").encode("ascii"))
    print(json.dumps({"tile_counts":{a:y["projection_counts"] for a,y in q.items()},"collisions":cols,
                      "tag_collision":boundary["chart_tag_collision"],"profile":budget},indent=2))


if __name__=="__main__":
    main()
