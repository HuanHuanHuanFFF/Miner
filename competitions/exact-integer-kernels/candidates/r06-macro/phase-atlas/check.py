"""Replay the actual phase interface and price it before building an exp producer."""

from collections import defaultdict
import ctypes as ct
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
import gzip
import importlib.util
import inspect
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZipFile

import llvmlite.binding as llvm
import numpy as np

from companion import emit
from make import HERE, HI, LO, Q, ROOT, SIGN, generate, sha

R05 = HERE.parents[1]/"r05-resume"
ARC = R05/"measurement/artifact-48755072668.zip"
TRACE = R05/"quotient-map/trace.py"
HEADER = ROOT/".runtime/eik-r01/eik.h"
M = 1<<23
U32 = 1<<32
ISAS = ("rv32im","thumbv6m")
SOLVERS = ("atlas","product")
SHARD_C = """
void top_row_census(uint32_t a, uint32_t count, uint32_t *out)
{
    for (uint32_t j = 0; j < count; ++j)
        out[j] = atlas_phase(a+j);
}
"""


def load_module(name,p):
    spec = importlib.util.spec_from_file_location(name,p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def replay_tools():
    assert sha(TRACE.read_bytes())=="be1bf1d01bd7e237d477ed48516e8caa291603ba90c35a48792a13e781f71421"
    m = load_module("atlas_trace",TRACE)
    a,b=inspect.getsource(m.rv32),inspect.getsource(m.thumb)
    rv="                assert f == 0\n                w = u * v"
    th="        elif h & 0xff00 == 0xb000:"
    assert a.count(rv)==b.count(th)==1
    a=a.replace(rv,"                assert f in (0, 3)\n"
                   "                w = u * v if f == 0 else (u * v) >> 32")
    b=b.replace(th,"""        elif h & 0xff00 == 0xb200:
            k = h >> 6 & 3
            bits = 8 if k & 1 else 16
            a = r[rs] & ((1 << bits) - 1)
            r[rd] = signed(a, bits) & MASK if k < 2 else a
"""+th)
    exec(a,vars(m)); exec(b,vars(m))
    return m,[sha(s.encode("ascii")) for s in (a,b)]


def data():
    model=load_module("central_model",HERE.parent/"central-budget/screen.py")
    assert sha(ARC.read_bytes())==model.ZIP_SHA
    with ZipFile(ARC) as z:
        x=z.read("r05-public-portfolio.jsonl.gz")
        a=json.loads(z.read("r05-public-portfolio.json"))
        p=json.loads(z.read("compare.json"))["champions"][model.REF]
    assert a["raw_sha256"]==sha(x) and a["source_sha256"]["50"]==model.REF
    old=defaultdict(list)
    for line in gzip.decompress(x).splitlines():
        t,f,w,_y,n=json.loads(line)
        old[t,f].append((int(w,16),n["50"]))
    for f in model.FUNCTIONS:
        assert [w for w,n in old[ISAS[0],f]]==[w for w,n in old[ISAS[1],f]]
    return old,model,a,p


def decimal_ln2():
    with localcontext() as c:
        c.prec=76
        mid=D(2).ln()
        return F(mid.next_minus()),F(mid.next_plus())


def magnitude(w):
    assert LO<=w<HI
    return ((w&(M-1))|M)*F(2)**((w>>23)-150)


def true_phase(w,bounds):
    x=magnitude(w&(SIGN-1))*Q
    lo,hi=x/bounds[1],x/bounds[0]
    return (-hi,-lo) if w>>31 else (lo,hi)


def grid(old,bounds):
    w=set(x for x,_ in old[ISAS[0],"exp"])
    w.update(v+s for s in (0,SIGN) for v in range(LO,HI,8191))
    w.update(v+s for s in (0,SIGN) for v in (0,1,0x7fffff,0x00800000,LO-1,LO,HI-1,HI,HI+1,
                                              0x7f800000,0x7f800001,0x7fffffff))
    seams=[]
    for k in range(1,12):
        lo,hi=LO,HI-1
        while hi-lo>1:
            mid=(lo+hi)//2
            if magnitude(mid)<k*bounds[0]:
                lo=mid
            else:
                assert magnitude(mid)>k*bounds[1]
                hi=mid
        for s in (0,SIGN):
            w.update(v+s for v in range(lo-2,hi+3))
            seams.append((lo+s,hi+s))
    return sorted(w),seams


def continuum_census(g,bounds):
    # Independent Q32 scale for the non-lattice physical target. At the largest
    # in-scope exponent no rounding is hidden by a final shift.
    a,b=(F(128,x)*U32 for x in reversed(bounds))
    c=a.numerator//a.denominator
    assert c==b.numerator//b.denominator
    assert (c+1)*(2*M-1)<1<<64
    U=np.uint64
    block=1<<18
    got=np.empty(block,dtype=np.uint32)
    max_tick=0
    lower_by_two=bad_if_floor=0
    witness=None
    for k in range(0,M,block):
        ms=np.arange(M+k,M+k+block,dtype=np.uint64)
        g.top_row_census(0x40800000+k,block,got.ctypes.data_as(ct.POINTER(ct.c_uint32)))
        lo,hi=ms*U(c),ms*U(c+1)
        np_out=got.astype(np.uint64)<<U(32)
        assert np.all(lo>=np_out)
        delta=hi-np_out
        assert int(delta.max())*4<9*U32
        max_tick=max(max_tick,int(delta.max()))
        lo_floor=lo>>U(32)
        below=lo_floor-got.astype(np.uint64)
        bad_if_floor+=int(np.sum(below>0))
        lower_by_two+=int(np.sum(below==2))
        if witness is None and np.any(below==2):
            p=int(np.flatnonzero(below==2)[0])
            assert lo[p]>>U(32)==hi[p]>>U(32)
            witness=[f"{0x40800000+k+p:08x}",int(got[p]),int(lo_floor[p])]
    return {"largest_input_binade_positive_full_c_words":M,
            "independent_q32_strict_upper_rank_tick_error":max_tick/U32,
            "definitely_below_true_floor":bad_if_floor,"at_least_two_ticks_below_floor":lower_by_two,
            "must_keep_phase_interval_not_exact_floor":witness}


def native(src,ws,seams,bounds):
    assert sha(HEADER.read_bytes())=="a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
    cc=os.environ.get("CC","gcc")
    flags=["-std=c11","-O2","-ffreestanding","-fno-builtin","-fsanitize=undefined",
           "-fsanitize-undefined-trap-on-error","-static-libgcc","-shared"]
    with tempfile.TemporaryDirectory(prefix="eik-phase-atlas-",dir=ROOT/".runtime") as tmp:
        d=Path(tmp)
        p=d/"probe.c"
        p.write_bytes(src+SHARD_C.encode("ascii"))
        out=d/("abi.dll" if os.name=="nt" else "abi.so")
        subprocess.run([cc,*flags,"-include",str(HEADER),str(p),"-o",str(out)],cwd=d,check=True,timeout=25)
        lib=ct.CDLL(str(out))
        fns={f:getattr(lib,f+"_phase") for f in SOLVERS}
        for g in fns.values():
            g.argtypes,g.restype=[ct.c_uint32],ct.c_uint32
        lib.top_row_census.argtypes=[ct.c_uint32,ct.c_uint32,ct.POINTER(ct.c_uint32)]
        lib.top_row_census.restype=None
        result={f:{} for f in fns}
        nerr={f:F(0) for f in fns}
        wrong_chart_pairs=defaultdict(list)
        try:
            full=continuum_census(lib,bounds)
            for w in ws:
                inside=LO<=(w&(SIGN-1))<HI
                if inside:
                    l,h=true_phase(w,bounds)
                    actual=l//Q
                    assert actual==h//Q
                for key,g in fns.items():
                    code=g(w)
                    result[key][w]=code
                    if not inside:
                        assert code==0
                        continue
                    assert code!=0
                    v=code-(U32 if w>>31 else 0)
                    assert v<=l<h<v+3,(key,hex(w),v,float(l),float(h))
                    nerr[key]=max(nerr[key],h-v)
                    if v//Q!=actual:
                        assert v//Q==actual-1
                        wrong_chart_pairs[key].append([f"{w:08x}",v//Q,actual])
        finally:
            if os.name=="nt":
                from _ctypes import FreeLibrary
                FreeLibrary(lib._handle)
    return result,{
        "scope":"directed Decimal ln2 cross-check of a phase enclosure, not fp32 exp correctness",
        "source_sha256":sha(src),"gcc":subprocess.check_output([cc,"--version"],text=True).splitlines()[0],
        "flags":flags,"c_abi_grid_words_per_entry":len(ws),
        "paired_exact_rational_seam_inputs":[[f"{x:08x}" for x in r] for r in seams],
        "worst_directed_phase_error_ticks":{k:float(v) for k,v in nerr.items()},
        "charted_too_low_despite_valid_interval":dict(wrong_chart_pairs),"largest_binade_census":full,
    }


def target(arr, values):
    t,hs = replay_tools()
    llvm.initialize_all_targets(); llvm.initialize_all_asmprinters()
    paths={}
    observations={}
    raw=[]
    for k,triple,cpu,ft,fn in (
        ("rv32im","riscv32-unknown-none-elf","generic-rv32","+m",t.rv32),
        ("thumbv6m","thumbv6m-none-eabi","cortex-m0plus","",t.thumb),
    ):
        tm=llvm.Target.from_triple(triple).create_target_machine(cpu=cpu,features=ft,opt=2,reloc="static",codemodel="small")
        ir=emit(arr,k=="rv32im")
        mod=llvm.parse_assembly(ir)
        mod.triple,mod.data_layout=triple,str(tm.target_data)
        mod.verify()
        p=llvm.create_pass_builder(tm,llvm.create_pipeline_tuning_options(speed_level=2))
        p.getModulePassManager().run(mod,p)
        mod.verify()
        obj=tm.emit_object(mod); asm=tm.emit_assembly(mod).encode("ascii")
        (HERE/f"phase-{k}.s").write_bytes(asm)
        out={}
        for f,d in values.items():
            pc,map_data,sz,rel=t.image(obj,f+"_phase")
            paths_by_sign=defaultdict(list)
            for w,expect in d.items():
                got,n=fn(pc,map_data,w)
                assert got==expect,(k,f,hex(w),hex(got),hex(expect))
                paths_by_sign["outside" if not got else ("negative" if w>>31 else "positive")].append((w,got,n))
                observations[k,f,w]=n
                raw.append([k,f,f"{w:08x}",f"{got:08x}",n])
            out[f]={g:t.aggregate(v) for g,v in paths_by_sign.items()}
        paths[k]={"ir_sha256":sha(ir.encode("ascii")),"elf_sha256":sha(obj),"asm_sha256":sha(asm),
                  "sections_both_probe_entries":sz,"relocations":rel,"paths":out}
    gz=gzip.compress("".join(json.dumps(r)+"\n" for r in raw).encode("ascii"),mtime=0)
    (HERE/"phase-trace.jsonl.gz").write_bytes(gz)
    return observations,{"scope":"C-equivalent companion O2 ELF phase prefix; MULHU allowed to the RV control",
                         "llvm":llvm.llvm_version_info,"trace_functions_sha256":hs,
                         "trace_sha256":sha(gz),"target":paths}


def budget(costs,old,model,archive,prior):
    weights={}
    base={}
    for (t,f),a in old.items():
        st=model.strata(a)
        p=model.measure(st,f,lambda f,s:None)
        weights[t,f]=p
        x=np.asarray([n for _,n in a])@p
        assert np.allclose(x,archive["targets"][t]["lanes"][f]["per_source"]["50"],atol=2e-11,rtol=0)
        base[t,f]=x

    def score(family,extra,charge_outside,size):
        v=0.
        for (t,f),m in base.items():
            x=m.copy()
            if family and f=="exp":
                pairs=old[t,f]
                diff=[costs[t,family,w]+extra-n if LO<=(w&(SIGN-1))<HI else
                      (costs[t,family,w] if charge_outside else 0) for w,n in pairs]
                x+=np.asarray(diff)@weights[t,f]
            h=prior["targets"][t]["functions"][f]["hard"]
            v+=float(np.log(x)@model.WEIGHTS)+.1*math.log(h["mean"])+.1*math.log1p(max(0,h["p999"]-20*x[0])/1e6)
        return math.exp(v/6)*math.prod((1+b/65536)**.25 for b in size)

    stock=score(None,0,False,[prior["bytes"][k] for k in ISAS])
    models={}
    for family in SOLVERS:
        models[family]={}
        for charge in (False,True):
            def ratio(n):
                return score(family,n,charge,[8192,8192])/stock
            m=None
            if ratio(0)<=.9:
                a,b=0.,256.
                assert ratio(b)>.9
                for _ in range(42):
                    c=(a+b)/2
                    if ratio(c)<=.9:
                        a=c
                    else:
                        b=c
                m=a
            models[family]["charge_outside" if charge else "free_outside"]={
                "ratio_at_extra_instructions":{str(n):ratio(n) for n in (0,4,8,12,16)},
                "max_extra_cost_for_ratio_point_nine":m,
            }
    return {"scope":"no exp2/normalization/rounding/guard budget credited except stated extra; Hard and other functions frozen; not S",
            "optimistic_full_new_code_tables_per_target":8192,"baseline_development_proxy":stock,"models":models,
            "archive_sha256":model.ZIP_SHA}


def save(name,d):
    (HERE/name).write_bytes((json.dumps(d,indent=2)+"\n").encode("ascii"))


def main():
    arr,src,build=generate()
    assert src==(HERE/"generated.c").read_bytes() and build==json.loads((HERE/"make.json").read_bytes())
    old,model,a,p=data()
    bounds=decimal_ln2()
    ws,seams=grid(old,bounds)
    h,host=native(src,ws,seams,bounds)
    save("host.json",host)
    costs,t=target(arr,h)
    t["source_sha256"]=sha(src)
    save("target.json",t)
    r=budget(costs,old,model,a,p)
    save("budget.json",r)
    print(json.dumps({"probe":{k:{f:{g:d["mean"] for g,d in d0.items()} for f,d0 in o["paths"].items()} for k,o in t["target"].items()},
                      "budget":r},indent=2))


if __name__=="__main__":
    main()
