"""Verify the actual C pair and charge its RAW cost with a free suffix."""
from collections import Counter,defaultdict
from contextlib import ExitStack
import ctypes as ct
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

from common import HERE,FWD,t,SHA,hx,isa,S,SIGN,LO,HI,FN,contains,mag
from emit import shape
from screen import rne,history,size_factor,project_iv

TILE = 4096
U64 = ct.c_uint64


def pair_fn(lib,n):
    f=getattr(lib,"pair_"+n)
    f.argtypes,f.restype=[ct.c_uint32],U64
    return f


def split(x):
    return x&(S-1),x>>32


def exact_v(w,fn):
    m=mag(w)
    if not contains(fn,w):
        return None
    # Independent bit decode (not the emitted subtraction/relative shifts).
    e=(m>>23)-127
    return ((1<<23)+(m% (1<<23)))*2**(e+(7 if fn=="tanh" else 6))


def python_pair(V,coeffs):
    h = V*V//S
    def scaled(xs):
        q=0
        for x in reversed(xs):
            q=q*h//S+x
        return q
    p=(scaled(coeffs["E"]["Q32"])*V//S)*2
    q=scaled(coeffs["D"]["Q32"])
    return p,q


def sign_input(k,w):
    return (w+(1<<23) if k in (1,2) else w)|(SIGN if k in (2,3) else 0)


def check_math(c,ref,core,sch):
    coeffs=core["Q32_polynomials"]
    ee=F(coeffs["E"]["max_horner_error_ticks"]);eq=F(coeffs["D"]["max_horner_error_ticks"])
    pe,qe=math.ceil(2*ee+2),math.ceil(eq)
    extra=math.ceil(S*F(sch["core_geometry"]["raw_adjacent_width_half_z_at_2"]))
    assert (pe,qe,extra)==(16,8,1)
    assert sum(coeffs["D"]["Q32"])+qe<S
    cert_counts=[Counter() for _ in range(4)]
    first={}
    j0=LO["tanh"]
    starts=[j0+(j<<23)+0x150000 for j in range(8)]+[HI["tanh"]-TILE]
    rows=[]
    analytic_point_count=0
    for j in sch["finite_convergence_receipts"]:
        w0=int(j["raw_tanh"],16)
        expect=[int(v,16) for v in j["certified_output_words_tanh_sigmoidpos_sigmoidneg"]]
        got=[ref["sigmoid" if k in (1,2) else "tanh"](sign_input(k,w0)) for k in range(3)]
        assert got==expect,(j,got)
        analytic_point_count+=3
    for start in starts:
        for zword in range(start,start+TILE):
            v=exact_v(zword,"tanh")
            p,q=split(c["tanh"](zword))
            assert (p,q)==python_pair(v,coeffs) and 0<p<q
            assert p>pe+extra and q>qe and p+pe<q-qe
            lr=F(p-pe-extra,q+qe)
            hr=F(p+pe,q-qe)
            assert 0<lr<hr<1
            iv=project_iv(lr,hr,True)
            t0=F(2*p*q,p*p+q*q)
            nom=(t0,(1+t0)/2,(1-t0)/2)
            a=[]
            for k,i in enumerate((0,1,2,0)):
                fn="sigmoid" if k in (1,2) else "tanh"
                w=sign_input(k,zword)
                assert split(c[fn](w))==(p,q)
                wn=ref[fn](w)
                sig=(w&SIGN) if fn=="tanh" else 0
                bad=rne(nom[i])|sig
                mn,mx=map(rne,iv[i])
                assert mn<=(wn^sig)<=mx
                pass_=mn==mx
                if pass_:assert mn|sig==wn
                cert_counts[k]["n"]+=1
                cert_counts[k]["offline_certified"]+=pass_
                cert_counts[k]["unguarded_mismatch"]+=bad!=wn
                if bad!=wn and str(k) not in first:
                    first[str(k)]={"input":hx(w),"p":p,"q":q,
                                   "unguarded":hx(bad),"exact_c":hx(wn),
                                   "permitted_rne_interval_magnitude":[hx(mn),hx(mx)]}
                a.append([hx(wn),hx(bad),pass_])
            rows.append([hx(zword),p,q,*a])
    return {"analytic_point_exact_c_pairs":analytic_point_count,"tanh_magnitude_full_tile_bases":list(map(hx,starts)),
            "tile_words":TILE,"projected_function_words":sum(z["n"] for z in cert_counts),
            "per_tanh_pos_sig_pos_sig_neg_tanh_neg":cert_counts,"first_unguarded_failures":first,
            "q32_component_bounds_ticks":{"P":pe,"D":qe,"lower_extra_for_exact_CF":extra},
            "projection_scope":"real GCC C produces the pair; external exact-rational double/projection only, "
                               "no RNE or fallback implemented or measured on the target"},rows


def target_grid(old,a,fn):
    lo,hi=LO[fn],HI[fn]
    w=set(old[a,fn])
    for sg in (0,SIGN):
        w.update(sg|v for v in (0,1,lo-1,lo,lo+1,hi-1,hi,hi+1,
                                0x7f800000,0x7f800001,0x7fc00042))
        for start in range(lo,hi,1<<23):
            for j in range(64):
                w.add((start+(j<<17)+((j*113+476)&0x1ffff))|sg)
    return sorted(w)


def experiment(dec,c,old,core):
    targets={}
    traces=[]
    costs={}
    for a,(_,_,_,runner) in t.ARCH.items():
        mi=(HERE/f"producer-{a}.ll").read_bytes()
        obj,asm=t.target_obj(dec,mi.decode("ascii"),a)
        ass=asm.encode("ascii")
        (HERE/f"producer-{a}.s").write_bytes(ass)
        paths={}
        static={}
        for fn in FN:
            fx=c[fn]
            name="pair_"+fn
            block=asm.split(f"\n{name}:\n")[1].split(".Lfunc_end")[0]
            muls=Counter(line.strip().split()[0] for line in block.splitlines()
                         if line.strip() and line.strip().split()[0] in ("mul","muls","mulhu"))
            if a=="rv32im":assert muls["mulhu"]==10
            static[fn]=muls
            entry,image,sz,rel=dec.image(obj,name)
            go=getattr(dec,runner)
            hist=[Counter(),Counter()]
            costs[a,fn]={}
            for w in target_grid(old,a,fn):
                y,n=go(entry,image,w)
                assert y==split(fx(w)),(a,fn,hx(w),y,split(fx(w)))
                row=0 if y==(0,0) else 1
                v=exact_v(w,fn)
                assert y==(python_pair(v,core["Q32_polynomials"]) if row else (0,0))
                assert bool(row)==contains(fn,w)
                hist[row][n]+=1
                last=old[a,fn].get(w)
                if last is not None:costs[a,fn][w]=n
                traces.append([a,fn,hx(w),*y,n,None if last is None else last[1]])
            paths[fn]={"outside":t.slim_hist(hist[0]),"pair_ready":t.slim_hist(hist[1])}
        targets[a]={"elf_sha256":SHA(obj),"asm_sha256":SHA(ass),"input_pair_exit_paths":paths,
                    "sections":sz,"relocations":rel,"static_low_and_high_mnemonics":static}
    return targets,traces,costs


def pay(old,costs,base):
    totals=defaultdict(float)
    pairs={}
    for (a,f),d in old.items():
        q=[[] for _ in (0,1)]
        g=[[0.]*3 for _ in range(5)]
        for w,(_,ref) in d.items():
            b=contains(f,w);c=costs[a,f][w]
            q[b].append((c,ref))
            val=(ref,c if b else ref,
                 max(1,c-8) if b else ref,
                 min(c,ref) if b else ref,c if b else ref+c)
            for i,p in enumerate(t.weight(w)):
                for j,bill in enumerate(val):
                    g[j][i]+=p*bill
        yes=q[1]
        pairs[a+"/"+f]={"inside":len(yes),"pair_producer_alone_strictly_faster_than_50":sum(c<ref for c,ref in yes),
                      "pair_cost_mean":sum(x[0] for x in yes)/len(yes),
                      "old_same_input_mean":sum(x[1] for x in yes)/len(yes)}
        for name,u in zip(("producer_paid_in_domain_only","gift_eight_more_instructions_inside",
                           "freely_choose_fastest_on_each_word","also_charge_actual_outside_dispatch"),g[1:]):
            totals[name]+=sum(p*math.log(x/y) for p,x,y in zip((.55,.30,.05),u,g[0]))
    factors={k:math.exp(v/6) for k,v in totals.items()}
    return {"scope":"give exact adjacent tighter bound, one doubling, quotient, output normalization, RNE "
                    "and all fallbacks FREE; pay only the observed Q32 K9 pair data path. exp/Hard/tails held",
            "per_target_fn_in_domain":pairs,"instruction_proxy":factors,
            "conditional_entire_linked_sizes":{
                str(n):{k:v*size_factor(base,{a:n for a in base}) for k,v in factors.items()}
                for n in (0,4096,8192)}}


def archive(name,rows):
    d="".join(json.dumps(x,separators=(",",":"))+"\n" for x in rows).encode("ascii")
    g=gzip.compress(d,mtime=0)
    (HERE/name).write_bytes(g)
    return {"rows":len(rows),"raw_sha256":SHA(d),"gzip_sha256":SHA(g)}


def main():
    start=t.stamp();tick=perf_counter()
    core,ssha=shape()
    sch=json.loads((HERE/"screen.json").read_bytes())
    doc=json.loads((HERE/"emit.json").read_bytes())
    assert doc["screen_sha256"]==ssha
    for n,s in doc["outputs_sha256"].items():
        assert SHA((HERE/n).read_bytes())==s
    for n in ("template.c","eik.h"):
        assert SHA((t.RUNTIME/n).read_bytes())==t.HASH[n]
    old,meta=history()
    assert meta==sch["developer_grid"]
    dec=isa()
    with TemporaryDirectory(prefix=".lc-native-",dir=HERE) as tmp,ExitStack() as stack:
        p=Path(tmp)
        ref=t.compile_dll(p,t.RUNTIME/"template.c","exact")
        stack.callback(t.release,ref)
        cand=t.compile_dll(p,HERE/"producer.c","producer",True)
        stack.callback(t.release,cand)
        c={f:pair_fn(cand,f) for f in FN}
        r={f:t.unary(ref,"eik_"+f) for f in FN}
        now=perf_counter()
        h,hrows=check_math(c,r,core,sch)
        h["seconds"]=perf_counter()-now
        now=perf_counter()
        q,qr,cost=experiment(dec,c,old,core)
        elapsed=perf_counter()-now
    summary={"start":start,"end":t.stamp(),"wall_seconds":perf_counter()-tick,
             "screen_sha256":ssha,"emit_sha256":SHA((HERE/"emit.json").read_bytes()),
             "driver_sha256":SHA((HERE/"check.py").read_bytes()),
             "read_only_helper_sha256":SHA(FWD.read_bytes()),"decoder_base_sha256":SHA(t.TRACE.read_bytes()),
             "fixed_exact_c_sha256":t.HASH["template.c"],"fixed_header_sha256":t.HASH["eik.h"],
             "host":{"platform":platform.platform(),"processor":os.getenv("PROCESSOR_IDENTIFIER"),
                     "python":sys.version,"gcc":sp.check_output([os.getenv("CC","gcc"),"--version"],text=True).splitlines()[0],
                     "llvm":dec.llvm.llvm_version_info},
             "host_numeric":h,"layout":q,"layout_seconds":elapsed,"paid_proxy":pay(old,cost,sch["base_linked_bytes"]),
             "projection_trace":archive("native-tiles.jsonl.gz",hrows),
             "target_trace":archive("pair-layout.jsonl.gz",qr),
             "scope":"portable host producer, compiled LLVM companion ELF pair ABI, no RNE, odd-grid, "
                     "target real fallback, official pinned Clang or QEMU in cost"}
    (HERE/"check.json").write_bytes((json.dumps(summary,indent=2)+"\n").encode("ascii"))
    print(h)
    for a,k in q.items():
        print(a,k["sections"],k["static_low_and_high_mnemonics"],
              {f:{b:(v["min"],v["max"]) for b,v in j.items()} for f,j in k["input_pair_exit_paths"].items()})
    print(summary["paid_proxy"])


if __name__=="__main__":
    main()
