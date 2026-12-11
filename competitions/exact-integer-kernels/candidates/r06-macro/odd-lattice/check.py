"""Round-to-odd projections, raw C producer differential, and paired dev cost."""
import ctypes as ct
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

from probe import (HERE, PREV, LO, HI, SIGN, MAX, B32, H, Q, G, MODE, t, deficit,
                   generate, generate_source, hx)


def yword(fn,w):
    return (w&(SIGN-1))+(H if fn=="tanh" else 0)


def in_scope(fn,w):
    return LO <= yword(fn,w) < HI


def charts(d):
    a=t.binade(d[0])+10
    b=t.binade(d[1])+10
    c=t.binade(1-2*d[1])+9
    e=t.binade(1-2*d[0])+9
    assert a==b and c==e and 2<=a<=8 and 2<=c<=8
    return a,c


def odd(d,q):
    a,b=(v*(1<<(q-1))//1 for v in d)
    assert a==b
    return (a<<1)|1


def word_model(u,k,fn,sign):
    # This reference applies *ties-to-even* even on bad tokens. The proved
    # Q33 case cannot tie. A Q32 witness is not due to assuming ties up.
    if fn=="tanh":
        a=B32-u; base=(k+117)<<23
    elif sign:
        a=u; base=(k+116)<<23
    else:
        a=u; k=9; base=0x3f800000
    hi,lo = divmod(a,1<<k)
    mid=1<<(k-1)
    r=hi+int(lo>mid or (lo==mid and hi&1))
    if fn=="tanh": return (base+r)|sign
    return base+r if sign else base-r


def boundaries():
    r=[]
    for tag,js in (("D", range(-7,-1)),("Y",range(-6,0))):
        for e in js:
            k=t.scale(e)
            def larger(w):
                d=deficit(w)
                v=d if tag=="D" else (2*d[0],2*d[1])
                mark=k if tag=="D" else 1-k
                assert v[0]>mark or v[1]<mark
                return v[1]<mark
            if larger(LO) or not larger(HI):
                continue
            s,u=LO,HI
            while u-s>1:
                m=(s+u)//2
                if larger(m): u=m
                else: s=m
            r.append((tag,e,u))
    return r


def grid(b):
    proposed={LO, HI, HI-1}
    # Fixed binade stratification + true exponent chart seams; analytic
    # constants are only coverage obligations, not used to fit the rows.
    for i,j in enumerate(range(LO,HI,8192)):
        proposed.add(j+((i*977+503)&8191))
    proposed.update(range(LO,LO+2048))
    for tag,e,y in b:
        proposed.update(range(y-32,y+33))
    return sorted(proposed)


def test_projection(lib,exact,b):
    picks = {"sigmoid":[lib.ol_positive,lib.ol_negative],"tanh":[lib.ol_tanhmag,lib.ol_tanhmag]}
    for k,fns in picks.items():
        for f in fns:
            f.argtypes=[ct.c_uint32]*2; f.restype=ct.c_uint32
    ref={k:t.unary(exact,"eik_"+k) for k in G}
    vals={k:{} for k in G}
    miss, fail, tape, stat=Counter(),{},[],Counter()
    extrema=[MAX,0,MAX,0,8,2,8,2]
    for y in grid(b):
        d=deficit(y)
        kd,kt=charts(d)
        u,v=odd(d,33),odd(d,32)<<1
        assert 256 < u < B32-256
        assert d[0]*(1<<33)>256 and d[1]*(1<<33)<B32-256
        extrema=[min(extrema[0],u),max(extrema[1],u),min(extrema[2],B32-u),max(extrema[3],B32-u),
                 min(extrema[4],kd),max(extrema[5],kd),min(extrema[6],kt),max(extrema[7],kt)]
        for fn in G:
            k=kt if fn=="tanh" else kd
            group=fn
            for si,sign in enumerate((0,SIGN)):
                w=(y-(H if fn=="tanh" else 0))|sign
                got=picks[fn][si](u,k)|(sign if fn=="tanh" else 0)
                want=ref[fn](w)
                assert got==word_model(u,k,fn,sign)==want,(fn,hx(w),hx(got),hx(want),k)
                vals[fn][w]=want
                alt=word_model(v,k,fn,sign)
                group=fn+("-" if sign else "+")
                stat[group]+=1
                if alt!=want:
                    miss[group]+=1
                    fail.setdefault(group,{"raw":hx(w),"y":hx(y),"Q33_odd":hx(u),
                                           "Q32_odd_rescaled":hx(v),"RNE_exact":hx(want),
                                           "RNE_from_Q32":hx(alt),"k":k})
                tape.append([fn,hx(w),hx(u),hx(want),hx(alt),k])
    result={"fixed_Q33_C_vs_exact_pairs":sum(stat.values()),"Q33_mismatch":0,
            "Q32_RNE_miss":miss,"Q32_witnesses":fail,"grid_pairs_by_lane":stat,
            "token_U_range":extrema[:2],"token_W_range":extrema[2:4],
            "kd_range":extrema[4:6],"kt_range":extrema[6:8],
            "first_words_after_chart_seams":[(tag,e,hx(w)) for tag,e,w in b]}
    return vals,tape,result


def test_union():
    total=loss=0
    for kd in range(2,9):
        for kt in range(2,9):
            g=min(kd,kt)-1
            mask=(1<<(kd-1))|(1<<(kt-1))|256
            for l in range(512):
                for delta in (0,1,2,3,7,16,31,64,127,255,511):
                    h=l+delta; p=(h>>g)-(l>>g)
                    c=(h>>g)<<g
                    flag=p>=2 or bool(p and ((c&-c)&mask))
                    truth=any(((h+(1<<(k-1)))>>k)!=((l+(1<<(k-1)))>>k) for k in (kd,kt,9))
                    assert flag==truth,(kd,kt,l,h,p,flag,truth)
                    total+=1
                    loss+=bool(p and not truth)
    return {"rigid_integer_interval_checks":total,
            "min_fence_rejected_but_union_had_no_midpoint":loss,"mismatches":0}


def simulate(shape, tab, au, fn, w):
    y=yword(fn,w)
    if not LO<=y<HI: return 0
    bits=MODE[shape][0]
    ix=(y-LO)>>bits
    b, a, *cv = tab[ix]
    kd,kt=au[ix][2:]
    r=(y-LO)&((1<<bits)-1)
    if shape=="chord":
        u=b-(((a&65535)*r+64)>>7)
    else:
        if a&SIGN:return 0
        a&=0xffffff; e=au[ix][0]
        r-=1<<(bits-1)
        c=cv[0]&0x1ffff
        u=b-((a*r+32768)>>16)+((c*((((r>>1)**2)>>15)))>>15)
        l,h=u-e,u+e
        if shape=="strict":
            if l>>1 != h>>1:return 0
        else:
            g=min(kd,kt)-1
            p=(h>>g)-(l>>g)
            if shape=="fence":
                if p:return 0
            else:
                if p>=2:return 0
                m=(h>>g)<<g
                if p and (m&-m)&((1<<(kd-1))|(1<<(kt-1))|256):return 0
    return word_model(u|1,kt if fn=="tanh" else kd,fn,w&SIGN)


def perf(hi, performance, verified, bytes_new):
    # Same original grid; counts integrate stratum weights. As in the r06
    # triage model, exp and Hard are fixed. Neither set is read.
    wt=(.55,.30,.05)
    ar_size={"rv32im":18960,"thumbv6m":20500}
    groups, sums={},[0.,0.,0.,0.]
    for (a,fn), d in hi.items():
        b,real,free,gift,k1=[[0.]*3 for _ in range(5)]
        mass,elig=[0.]*3,[0.]*3
        for w,(p,old) in d.items():
            hit,n=performance[a,fn][w]
            domain=in_scope(fn,w)
            if hit: assert domain
            for j,u in enumerate(t.weight(w)):
                b[j]+=u*old
                real[j]+=u*(n if hit and verified else old+n)
                free[j]+=u*(min(n,old) if hit and verified else old)
                gift[j]+=u*(min(n,old) if domain else old)
                k1[j]+=u*(min(n,old) if domain else old+2)
                mass[j]+=u*bool(hit and verified)
                elig[j]+=u*domain
        for i,g in enumerate((real,free,gift,k1)):
            sums[i]+=sum(q*math.log(x/h) for q,x,h in zip(wt,g,b))
        groups[f"{a}/{fn}"]={"baseline":b,"available_mass":elig,"certified_mass":mass,
                             "confirmed_cheapest_per_word":free,"paid_dispatch_and_miss":real}
    size_mult=math.prod((1+(ar_size[a]+bytes_new[a])/65536)/(1+ar_size[a]/65536) for a in ar_size)**.25
    ideal_ratios={}
    def ideal(k,costed):
        cum=0.
        for (a,fn),d in hi.items():
            L,R=[0.]*3,[0.]*3
            for w,(_,old) in d.items():
                z=in_scope(fn,w)
                n=(k if z else old+2) if costed else (min(old,k) if z else old)
                for j,p in enumerate(t.weight(w)):
                    L[j]+=p*old
                    R[j]+=p*n
            cum+=sum(q*math.log(y/x) for q,x,y in zip(wt,L,R))
        return math.exp(cum/6)*(
               math.prod((1+(ar_size[a]+8192)/65536)/(1+ar_size[a]/65536) for a in ar_size)**.25 if costed else 1.)
    for ca in (False,True):
        lk=1.
        if ideal(lk,ca)<=.9:
            rk=64.
            for _ in range(30):
                m=(lk+rk)/2
                if ideal(m,ca)<=.9:lk=m
                else:rk=m
        ideal_ratios["8KiB_2_out" if ca else "free_size_dispatch"]=lk if ideal(lk,ca)<=.9 else None
    return {"per_lane":groups,"sized_factor":size_mult,"paid_attempt_then_full_#50":math.exp(sums[0]/6),
            "free_select_certified":math.exp(sums[1]/6),
            "even_if_return_cost_in_domain_always_correct_and_free_select":math.exp(sums[2]/6),
            "gift_even_if_all_pending_return_is_correct_charge_2_out_and_size":math.exp(sums[3]/6)*size_mult,
            "ideal_constant_cost_for_same_two_function_domain_ratio_0.90":ideal_ratios,
            "scope":"compute on developer strata; excluding Hard and tail changes. Not S."}


def tape(fn,list_of_rows):
    raw=b"".join(json.dumps(a,separators=(",",":")).encode()+b"\n" for a in list_of_rows)
    b=gzip.compress(raw,mtime=0)
    (HERE/f"{fn}.jsonl.gz").write_bytes(b)
    return {"rows":len(list_of_rows),"raw_sha256":t.sha(raw),"gzip_sha256":t.sha(b)}


def main():
    start=t.stamp()
    for p in ("template.c","eik.h"):
        assert t.sha((t.RUNTIME/p).read_bytes())==t.HASH[p]
    hist=t.history(); isa=t.load_isa()
    b = boundaries()
    phases = test_union()
    receipt={"start":start,"seed":None,"kit":"5a32428ad4aa23bce737d50a738ace24ddeeed2e",
             "history_commit":"c7c132f4513e9b87575578536242d787c9d26813","candidate_commit":None,
             "sources":{"dev_sha256":t.HASH["history"],"#50_sha256":t.HASH["#50"],
                        "template_sha256":t.HASH["template.c"],"header_sha256":t.HASH["eik.h"],
                        "projector_sha256":t.sha((HERE/"projector.c").read_bytes()),
                        "check_sha256":t.sha(Path(__file__).read_bytes()),
                        "generator_sha256":t.sha((HERE/"probe.py").read_bytes()),
                        "counter_tools_sha256":t.sha(PREV.read_bytes()),
                        "interpreter_sha256":t.sha(t.TRACE.read_bytes())},
             "env":{"gcc":sp.check_output([os.environ.get("CC","gcc"),"--version"],text=True).splitlines()[0],
                    "platform":platform.platform(),"cpu":os.getenv("PROCESSOR_IDENTIFIER"),
                    "python":sys.version,"llvm":isa.llvm.llvm_version_info},
             "phase_logic":phases,"modes":{},
             "scope":"body diagnostic, not scored or holdout, native C and companion IR ISA; "
                     "tap only public historical cost trace, no new Hard set"}
    guards, instr=[],[]
    with TemporaryDirectory(prefix=".ol-test-",dir=HERE) as d, ExitStack() as stack:
        work=Path(d)
        exact=t.compile_dll(work,t.RUNTIME/"template.c","exact")
        proj=t.compile_dll(work,HERE/"projector.c","projector",True)
        for lib in (exact,proj):stack.callback(t.release,lib)
        vals,ptape,pres=test_projection(proj,exact,b)
        receipt["projection"]=pres
        for fn in G:
            ref=t.unary(exact,"eik_"+fn)
            for w,(y,n) in hist["rv32im",fn].items():
                check=vals[fn].get(w)
                if check is None:
                    check=ref(w); vals[fn][w]=check
                assert y==check==hist["thumbv6m",fn][w][0]
        for s in MODE:
            table,au,census=generate(s)
            c,ir=generate_source(s,table)
            fp=HERE/f"{s}.c"
            fp.write_bytes(c.encode("ascii"))
            lib=t.compile_dll(work,fp,s,True); stack.callback(t.release,lib)
            checked={}
            meta={"table_bytes":4*MODE[s][1]*len(table),"error_radius_max_ticks":max(a[0] for a in au),
                  "error_radius_min_ticks":min(a[0] for a in au),
                  "row_census":census,"c_source_sha256":t.sha(fp.read_bytes()),"IR_sha256":t.sha(ir.encode("ascii")),
                  "native":{},"targets":{}}
            for f in G:
                native=t.unary(lib,f); nstats=Counter(); wits={}
                checked[f]={}
                for w,want in sorted(vals[f].items()):
                    v=native(w)
                    assert v==simulate(s,table,au,f,w),(s,f,hx(w),hx(v))
                    if v:
                        nstats["computed"]+=1
                        if v!=want:
                            assert s=="chord",(s,f,hx(w),hx(v),hx(want))
                            nstats["wrong"]+=1
                            sign=w>>31
                            wits.setdefault(str(sign),{"w":hx(w),"actual":hx(v),"exact_c":hx(want)})
                    else:
                        nstats["unresolved" if in_scope(f,w) else "out_of_scope"]+=1
                    checked[f][w]=v
                    guards.append([s,f,hx(w),hx(want),hx(v)])
                meta["native"][f]={"exact_pairs":len(vals[f]),"status":nstats,"bad_first_per_sign":wits}
            performance={}; sizes={}
            for ar in t.ARCH:
                elf,asm=t.target_obj(isa,ir,ar)
                (HERE/f"{s}-{ar}.s").write_bytes(asm.encode("ascii"))
                result={}
                for f in G:
                    pc,mp,sz,rel=isa.image(elf,f)
                    run=getattr(isa,t.ARCH[ar][3])
                    cc=Counter(); rr={}; ret={}
                    for w,(want,old) in sorted(hist[ar,f].items()):
                        got,n=run(pc,mp,w)
                        assert got==checked[f][w],(s,ar,f,hx(w),hx(got))
                        k="body_return" if got else "unresolved" if in_scope(f,w) else "outside"
                        key=f"{w>>31}/{k}"
                        cc[key]+=1; rr.setdefault(key,Counter())[n]+=1
                        ret[w]=(got,n)
                        instr.append([s,ar,f,hx(w),hx(got),n,old])
                    result[f]={k:t.slim_hist(z) for k,z in rr.items()}
                    performance[ar,f]=ret
                    sizes[ar]=sum(sz.values())
                meta["targets"][ar]={"elf_sha256":t.sha(elf),"assembly_sha256":t.sha(asm.encode("ascii")),
                                     "text_and_table":sz,"lanes":result,"relocs":rel}
            meta["cost"]=perf(hist,performance,s!="chord",sizes)
            receipt["modes"][s]=meta
            print(s,meta["native"],meta["cost"]["free_select_certified"],
                  meta["cost"]["even_if_return_cost_in_domain_always_correct_and_free_select"],flush=True)
    receipt["raw"]={"projection":tape("projected",ptape),"native":tape("native",guards),"target":tape("instructions",instr)}
    receipt["end"]=t.stamp()
    (HERE/"receipt.json").write_bytes((json.dumps(receipt,indent=2)+"\n").encode("ascii"))


if __name__=="__main__":
    main()
