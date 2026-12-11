"""Measure actual branches; all warp and coefficient gifts stay diagnostic."""
from collections import Counter
from contextlib import ExitStack
import ctypes as ct
import gzip
import json
import math
import os
from pathlib import Path
import platform
from random import Random
import subprocess as sp
import sys
from tempfile import TemporaryDirectory
from time import perf_counter

from common import HERE,FWD,t,SHA,hx,pinned,decoder,N,BASES,B,MASK
from screen import load

FN=("ordinary17","negacyclic17","gift_constant_exp","gift_row_exp")
ARITY={f:(3 if f=="gift_row_exp" else 2) for f in FN}
U=ct.c_uint32
RND=0x5A8E17
X0=BASES[0]
H=(3<<17)|1


def func(lib,n):
    f=getattr(lib,n)
    f.argtypes,f.restype=[U]*ARITY[n],U
    return f


def unsigned_fold(x,y):
    # Unbounded-integer fold, without a limb representation or its carries.
    p=x*y
    a=(p%(B*B))-(p//(B*B))
    return (((a+B//2) & (B*B-1))>>17)


def valid_packets(doc):
    r=Random(RND)
    grows=[]
    for h in doc["negacyclic"]["same_row_low32_collision"]:
        z=int(h["packed_x"],16), int(h["packed_gain"],16)
        grows.append((*z,h["diag"]))
    for _ in range(4096):
        x,v=r.randrange(N),r.randrange(1<<14)
        s,c=r.randrange(12),r.randrange(12)
        real=x*c-v*s
        d=x*s+v*c
        if abs(real)<=B//2-2 and d<B:
            grows.append((x+v*B,c+B*s,d))
    assert len(grows)>150 and all(unsigned_fold(x,y)==d for x,y,d in grows)
    bare=[(r.getrandbits(32),r.getrandbits(32)) for _ in range(2048)]
    plain=[(x,y,(((x*y)&MASK)>>15)) for x,y in bare]
    folded=grows+[(x,y,unsigned_fold(x,y)) for x,y in bare]
    return plain,folded,len(grows)


def simulate(c,old,doc):
    y0=old[0][0]
    z={f:[] for f in FN}
    z["ordinary17"],z["negacyclic17"],ng=valid_packets(doc)
    v=[]
    specs=(("gift_constant_exp",()),("gift_row_exp",(H,)))
    for j,out in enumerate(old[0]):
        d=y0-out; warp=d-3*j
        for n,extra in specs:
            z[n].append((X0+j,warp,*extra,out))
        v.append(warp)
    for w in (0,0x7f800000,0xff800001,X0-1,X0+N,X0+N+1,BASES[1]):
        for n,extra in specs:
            z[n].append((w,0,*extra,0))
    for f,rows in z.items():
        for *x,y in rows:
            assert c[f](*x)==y,(f,list(map(hx,x)),hx(c[f](*x)),hx(y))
    wrong=c["gift_constant_exp"](X0+2,v[2]-1)
    assert wrong==old[0][2]+1
    point={"w":hx(X0+2),"correct_warp":v[2],"warp_one_too_low":v[2]-1,
           "unguarded_result_for_bad_warp":hx(wrong),"exact_c":hx(old[0][2])}
    info={"same_coefficient_valid_ideal_fixture_exact_c_word_comparisons":2*N,
          "same_distinct_natural_full_tile_words":N,"packed_valid_algebra_cases":ng,
          "packing_diagnostic_synthetic_seed":RND,
          "guard_removal_fixture":point,"scope":"gift 'v=R-3*r' and optional live gain, no shipped RNE or warp generation"}
    return z,info


def layout(d,z):
    out={}
    traces=[]
    for a,(_,_,_,hook) in t.ARCH.items():
        ir=(HERE/f"probe-{a}.ll").read_text(encoding="ascii")
        elf,asm=t.target_obj(d,ir,a)
        ass=asm.encode("ascii")
        (HERE/f"probe-{a}.s").write_bytes(ass)
        ret={}
        inst={}
        for f in FN:
            k,mem,sz,rel=d.image(elf,f)
            block=asm.split(f"\n{f}:\n",1)[1].split(".Lfunc_end",1)[0]
            ops=Counter(row.strip().split()[0] for row in block.splitlines()
                        if row.strip() and row.strip().split()[0] in ("mul","muls","mulhu"))
            inst[f]=ops
            landed,skip=Counter(),Counter()
            for *x,y in z[f]:
                a0,c=getattr(d,hook)(k,mem,tuple(x+[0]*(3-len(x))))
                assert a0==y,(a,f,list(map(hx,x)),hx(y),hx(a0))
                kind="outside" if f.startswith("gift_") and y==0 else "body"
                (landed if kind=="body" else skip)[c]+=1
                traces.append([a,f,list(map(hx,x)),hx(y),c,kind])
            ret[f]={"body":t.slim_hist(landed),"outside":t.slim_hist(skip)}
        out[a]={"paths":ret,"mul_mnemonics":inst,"ELF_sha256":SHA(elf),"asm_sha256":SHA(ass),
                "sections":sz,"relocations":rel}
    return out,traces


def weights(fn,w):
    if fn!="exp":
        return t.weight(w)
    e=(w>>23)&255
    n=64 if 96<=e<=134 else 4
    q=(w&0x7fffff)//((1<<23)//n)
    s=math.ldexp(1.,e-127)/(3*math.sqrt(2))
    p=0. if e in (0,255) else (.9 if w>>31 else .1)*(math.erfc(s*(1+q/n))-math.erfc(s*(1+(q+1)/n)))
    return (p,1/(78*n) if 96<=e<=134 else 0.,1/(512*n))


def dev_grid():
    m=t.HISTORY.with_suffix("").with_suffix(".json").read_bytes()
    old=json.loads(m)
    assert old["scope"]=="custom diagnostic only; no score corpus, hard or seed; optimistic score proxy hard 1, size 0"
    gz=t.HISTORY.read_bytes()
    sha=SHA(gz)
    assert sha==old["raw_sha256"]==t.HASH["history"] and old["source_sha256"]["50"]==t.HASH["#50"]
    rows={}
    for l in gzip.decompress(gz).splitlines():
        a,f,w,y,n=json.loads(l)
        rows.setdefault((a,f),{})[int(w,16)]=n["50"],int(y,16)
    assert len(rows)==6
    for (a,f),items in rows.items():
        assert len(items)==6728
        target=old["targets"][a]["lanes"][f]["per_source"]["50"]
        for i in range(3):
            assert abs(target[i]-sum(weights(f,w)[i]*n for w,(n,_) in items.items()))<1e-10
    return rows,{"history":sha,"metadata":SHA(m),"public50_src":t.HASH["#50"],"kit":old["kit"],"seed":None}


def portal(old,tg,doc):
    reg=(HERE.parent/"footprint-budget/result.json").read_bytes()
    sizes=json.loads(reg)["base_total_linked_bytes"]
    same=[]
    r={ar:{f:tg[ar]["paths"][f]["body"]["min"] for f in ("gift_constant_exp","gift_row_exp")} for ar in t.ARCH}
    for (a,f),z in old.items():
        if f=="exp":
            for w,(cost,y) in z.items():
                if X0<=w<X0+N:
                    same.append([a,hx(w),hx(y),cost,*r[a].values()])

    def proxy(f,test_credit=0.,free_pick=False):
        acc=0.
        for (a,n),tile in old.items():
            x,y=[0.]*3,[0.]*3
            g=r[a][f]+test_credit
            for w,(ref,_) in tile.items():
                c=ref
                # Gift the cheapest READY body cost to the entire central
                # interval of ALL three functions, arbitrary warp free. No
                # extrapolation is claimed; this is a contradictory stress.
                if -5<=((w>>23)&255)-127<=2:
                    c=min(g,ref) if free_pick else g
                for i,p in enumerate(weights(n,w)):
                    x[i]+=p*ref
                    y[i]+=p*c
            acc+=sum(q*math.log(a/b) for q,a,b in zip((.55,.30,.05),y,x))
        return math.exp(acc/6)

    def size_ratio(z):
        return math.prod((1+z/65536)/(1+d/65536) for d in sizes.values())**.25

    pay={}
    for f in ("gift_constant_exp","gift_row_exp"):
        paid=proxy(f);choice=proxy(f,free_pick=True)
        scenarios={}
        for sz in (0,4096,8192):
            m=size_ratio(sz)
            scenarios[sz]={"paid_in_domain":paid*m,"oracle_choose_fastest":choice*m}
            if paid*m<.9:
                i,j=0.,100.
                for _ in range(34):
                    c=(i+j)/2
                    if m*proxy(f,c)<=.9:i=c
                    else:j=c
                scenarios[sz]["maximum_universal_extra_inside_cost_before_0p90"]=i
        pay[f]=scenarios
    return {"scope":"gifts true warp and known row, all three functions e=-5..2 given single "
                    "tile's BEST exact-dot costs; otherwise #50 owned costs; Hard/tail held. "
                    "0/4096/8192 denotes entire linked bytes not code added; not official S or a lower bound",
            "total_linked_size_scenarios":pay,"footprint_model_sha256":SHA(reg),
            "same_word_target_fn_on_actual_first_tile":same,
            "column_same_word_hit": "arch,input,exact-c,old#50,constant gift,register row gift",
            "conditional_literal_costs":{k:doc["negacyclic"][k] for k in (
                "table_cost_if_literal_fixed_width_random_access_warp_for_one_tile",
                "literal_8B_rows_for_five_projections_e_neg5_to_2")}}


def main():
    start=t.stamp();now=perf_counter()
    doc,m,sha=load()
    e=json.loads((HERE/"emit.json").read_bytes())
    assert e["screen_sha256"]==sha
    for n,s in e["generated_sha256"].items():
        assert SHA((HERE/n).read_bytes())==s
    pinned()
    d=decoder()
    with TemporaryDirectory(prefix=".pd-layout-",dir=HERE) as tmp,ExitStack() as stack:
        p=Path(tmp)
        test=t.compile_dll(p,HERE/"probe.c","probe",True)
        stack.callback(t.release,test)
        exact=t.compile_dll(p,t.RUNTIME/"template.c","exact")
        stack.callback(t.release,exact)
        f=t.unary(exact,"eik_exp")
        # All natural words are hit against a newly compiled independent reference.
        assert all(f(base+j)==y for base,ys in zip(BASES,m) for j,y in enumerate(ys))
        z,host=simulate({f:func(test,f) for f in FN},m,doc)
        ts=perf_counter()
        targets,trace=layout(d,z)
        secs=perf_counter()-ts
    # Development statistics are read only after layouts/constants are frozen.
    old,stamp=dev_grid()
    p=portal(old,targets,doc)
    raw="".join(json.dumps(v,separators=(",",":"))+"\n" for v in trace).encode("ascii")
    gz=gzip.compress(raw,mtime=0)
    (HERE/"isolation-trace.jsonl.gz").write_bytes(gz)
    out={"start":start,"end":t.stamp(),"wall_seconds":perf_counter()-now,"isa_seconds":secs,
         "screen_sha256":sha,"emit_sha256":SHA((HERE/"emit.json").read_bytes()),
         "driver_sha256":SHA((HERE/"check.py").read_bytes()),"helper_sha256":SHA(FWD.read_bytes()),
         "decoder_base_sha256":SHA(t.TRACE.read_bytes()),"fixed_exact_c_sha256":t.HASH["template.c"],
         "fixed_header_sha256":t.HASH["eik.h"],"old_fixed_dev":stamp,
         "environment":{"platform":platform.platform(),"cpu":os.getenv("PROCESSOR_IDENTIFIER"),
                        "python":sys.version,"gcc":sp.check_output([os.getenv("CC","gcc"),"--version"],text=True).splitlines()[0],
                        "llvm":d.llvm.llvm_version_info},
         "pinned_O2_recheck_complete_words":2*N,"host":host,"targets":targets,"budget":p,
         "trace":{"rows":len(trace),"raw_sha256":SHA(raw),"gzip_sha256":SHA(gz)},
         "scope":"real portable C and companion O2 ELF actual instructions, only isolation and gift diagnostics; "
                 "no target fallback or full RNE covering unknown warp"}
    (HERE/"check.json").write_bytes((json.dumps(out,indent=2)+"\n").encode("ascii"))
    print(host)
    for a,q in targets.items():
        print(a,q["sections"],q["mul_mnemonics"],
              {k:{j:(c["min"],c["max"]) for j,c in s.items()} for k,s in q["paths"].items()})
    print(p)


if __name__=="__main__":
    main()
