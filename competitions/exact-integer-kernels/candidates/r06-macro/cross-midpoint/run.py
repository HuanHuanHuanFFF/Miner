"""Compile C11, check against exact-c, replay the complete register-entry leaves."""

from collections import Counter, defaultdict
from contextlib import contextmanager
import ctypes as ct
from fractions import Fraction as F
import gzip
import importlib.util
import inspect
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic
from zipfile import ZipFile

import llvmlite.binding as llvm

from companion import make
from design import (BASE, BOUNDS, END, FN, HERE, M, Q, ROOT, U, chart, digest,
                    low_model, p2, packet_truth, projection, save, scenarios, value)

R05=HERE.parents[1]/"r05-resume"
ZIP=R05/"measurement/artifact-48755072668.zip"
ZIP_H="23fca8599904704734047723a341e658d65b3854d9b1a923ad7e14457e43c1df"
BASE_H="88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
TRACE=R05/"quotient-map/trace.py"
TRACE_H="be1bf1d01bd7e237d477ed48516e8caa291603ba90c35a48792a13e781f71421"
EIK_H=ROOT/".runtime/eik-r01/eik.h"
REF=ROOT/".runtime/eik-r01/template.c"
HDR_H="a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
REF_H="3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"
CC=os.environ.get("CC","gcc")
FLAGS=["-std=c11","-O2","-ffreestanding","-fno-builtin","-ftrivial-auto-var-init=zero",
       "-fsanitize=undefined","-fsanitize-undefined-trap-on-error","-ftrapv"]


def archive():
    assert digest(ZIP.read_bytes())==ZIP_H
    with ZipFile(ZIP) as z:
        assert digest(z.read("former-50.c"))==BASE_H
        raw=z.read("r05-public-portfolio.jsonl.gz")
        assert digest(raw)==json.loads(z.read("r05-public-portfolio.json"))["raw_sha256"]
    data=defaultdict(dict)
    for v in gzip.decompress(raw).splitlines():
        t,f,w,y,n=json.loads(v)
        w=int(w,16)
        if BASE <= (w&0x7fffffff)<END:
            data[t,f][w]=(int(y,16),n["50"])
    assert len(data)==6 and all(len(v)==1152 for v in data.values())
    return data,digest(raw)


def fixtures(a):
    for fn in FN:
        fixed=set(a["rv32im",fn])
        assert fixed==a["thumbv6m",fn].keys()
        for sig in (0,1<<31):
            for e in range(-5,4):
                b=sig|((e+127)<<23)
                fixed.update((b,b+1,b+M//2,b+M-2,b+M-1))
                fixed.update(b+i for i in range(0,M,262139))
        for w in sorted(fixed):
            for row in scenarios(w,fn):
                yield fn,w,*row


@contextmanager
def native():
    assert digest(EIK_H.read_bytes())==HDR_H and digest(REF.read_bytes())==REF_H
    with TemporaryDirectory(prefix="mbcheck-",dir=HERE) as tm:
        p=Path(tm)
        w=p/"wrapper.c"
        w.write_bytes("".join(f"""uint32_t cm_{fn}(uint32_t,uint32_t,uint32_t,uint32_t);
uint32_t bound_{fn}(uint32_t w, uint32_t k, uint32_t m, uint32_t n) {{
    uint32_t y=cm_{fn}(w,k,m,n);
    return y ? y : eik_{fn}(w);
}}
""" for fn in FN).encode("ascii"))
        dll=p/("check.dll" if os.name=="nt" else "check.so")
        env=dict(os.environ,TMP=tm,TEMP=tm,TMPDIR=tm)
        subprocess.run([CC,*FLAGS,"-include",str(EIK_H),"-shared","-static-libgcc",
                        str(HERE/"kernel.c"),str(w),str(REF),"-o",str(dll)],
                       cwd=p,env=env,check=True,timeout=30)
        lib=ct.CDLL(str(dll))
        for f,n in ([("cm_cell",3)]+[(p+f,1 if p=="eik_" else 4)
                                     for f in FN for p in ("cm_","bound_","eik_")]):
            func=getattr(lib,f)
            func.argtypes=[ct.c_uint32]*n
            func.restype=ct.c_uint32
        try:
            yield lib
        finally:
            if os.name=="nt":
                from _ctypes import FreeLibrary
                FreeLibrary(lib._handle)


def replay_engine():
    assert digest(TRACE.read_bytes())==TRACE_H
    i=importlib.util.spec_from_file_location("cross_trace",TRACE)
    t=importlib.util.module_from_spec(i)
    i.loader.exec_module(t)
    hs={}
    for n,line,regs in (("rv32","    r[1], r[2], r[10] = STOP, STACK, word","r[11:11+len(args)]"),
                        ("thumb","    r[0], r[13], r[14] = word, STACK, STOP | 1","r[1:1+len(args)]")):
        src=inspect.getsource(getattr(t,n))
        assert src.count(line)==1 and src.count("(start, maps, word)")==1
        src=src.replace("(start, maps, word)","(start, maps, word, args)").replace(line,line+f"\n    {regs} = args")
        if n=="thumb":
            mark="        elif h & 0xff00 == 0xb000:"
            assert src.count(mark)==1
            src=src.replace(mark,"""        elif h & 0xff00 == 0xb200:
            k = h >> 6 & 3
            bits = 8 if k & 1 else 16
            a = r[rs] & ((1 << bits) - 1)
            r[rd] = signed(a, bits) & MASK if k < 2 else a
"""+mark)
        exec(src,vars(t)); hs[n]=digest(src.encode("ascii"))
    return t,hs


def bad_lift(lib,rows):
    # Natural input and analytic E, but deliberate breach of rank distance.
    # Preserve the binade: this isolates the mod-2^32 lift failure.
    for f,w,label,c,m,n,_,_,_,_,_,y in rows:
        if label!="oracle_rank" or chart(w,f)!="sigmoid+": continue
        for j in (2,-2,3,-3,4,-4,5,-5,6,-6):
            k=c+j
            if (c^k)>>23 or not (k&(M-1)): continue
            got,route=low_model(w,f,k,m,n)
            if got and y!=got:
                if route!="unchanged": continue
                z,d,_=projection(w,f,k,m,n)
                lift=(z+(1<<31))%U-(1<<31)
                if abs(z-lift)<U: continue
                assert getattr(lib,"eik_"+f)(w)==y and getattr(lib,"cm_"+f)(w,k,m,n)==got
                _,_,lo,hi,_,el,eh=packet_truth(w,f)
                ulp=p2(((k>>23)&255)-150)
                ends=sorted((abs((lo-value(k))/ulp),abs((hi-value(k))/ulp)))
                assert not lo<=value(k)<=hi and F(7,8)<ends[0]<=ends[1]<2
                dl,dh=Q*(1+el),Q*(1+eh)
                exact_residues=[dd*(ff-value(k))/ulp-(z-lift)
                                for ff in (lo,hi) for dd in (dl,dh)]
                assert max(map(abs,exact_residues))<dl/2
                scale=1<<24
                return {"fn":f,"input":f"{w:08x}","wrong_candidate":f"{k:08x}",
                        "returned_without_rank_radius":f"{got:08x}","exact_c":f"{y:08x}",
                        "candidate_rank_offset":j,"exact_integer_center_det":z,
                        "aliased_signed_low_word":lift,"integer_d":d,"m":m,"n":n,
                        "true_candidate_distance_ulp_range_from_rational_bound": [
                            (ends[0]*scale//1)/scale,(-((-ends[1]*scale)//1))/scale],
                        "even_exact_E_after_wrong_lift_is_strictly_inside_candidate_cell":True}
    raise AssertionError("no deliberate breach found")


def summary(t,rows):
    d=defaultdict(list)
    for f,w,sc,route,n in rows:
        k=f+"/"+sc+"/"+route
        d[k].append((w,0,n))
    return {k:t.aggregate(v) for k,v in d.items()}


def main():
    t0=monotonic()
    old,archive_hash=archive()
    rows=list(fixtures(old))
    raw_packets=[]
    host=Counter()
    with native() as lib:
        for f,w,sc,c,m,n,y,route,p,d,ideal,ex in rows:
            ref=getattr(lib,"eik_"+f)(w)
            assert ref==ex and (not y or y==ref),(f,hex(w),hex(ex),hex(ref))
            assert getattr(lib,"cm_"+f)(w,c,m,n)==y,(f,hex(w),sc,y)
            assert getattr(lib,"bound_"+f)(w,c,m,n)==ex
            if route!="seam": assert lib.cm_cell(c,p,d)==ideal,(f,hex(w),sc,ideal)
            host[f+"/"+sc+"/"+route]+=1
            raw_packets.append([f,f"{w:08x}",sc,f"{c:08x}",m,n,f"{y:08x}",route,p,d,ideal,f"{ex:08x}"])
        witness=bad_lift(lib,rows)
    p0=gzip.compress(("".join(json.dumps(v,separators=(",",":"))+"\n" for v in raw_packets)).encode("ascii"),mtime=0)
    (HERE/"packets.jsonl.gz").write_bytes(p0)
    save(HERE/"host.json",{
        "scope":"GCC UB-trap: two labelled sets of caller-certified packets; actual full fixed exact-c called in a test wrapper on miss",
        "source_sha256":digest((HERE/"kernel.c").read_bytes()),"reference_sha256":REF_H,
        "compiler":subprocess.check_output([CC,"--version"],text=True).splitlines()[0],"flags":FLAGS,
        "fixture_policy":"archived seedless words in natural central domain plus 33 equally stepped words/binade & 5 edges; candidates exact or perturbed +/-3/8 ULP; off-contract seam perturbations deleted without testing that packet",
        "packet_count":len(rows),"accepted":sum(n for k,n in host.items() if k.endswith(("unchanged","adjacent"))),
        "actual_reference_fallback_calls":sum(n for k,n in host.items() if k.endswith(("seam","ambiguous"))),
        "mismatches_on_contract":0,"routes":dict(host),"guards":BOUNDS,
        "out_of_contract_low_word_counterexample":witness,
        "raw_packet_fields":["fn","w","scenario","candidate","m","n","accepted_or_zero","route",
                             "ideal_phase","ideal_d","ideal_dyadic_relation_result","exact_c"],
        "packets_gzip_sha256":digest(p0),
    })
    t,extensions=replay_engine()
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    ir=make()
    raw=[]
    results={}
    for name,triple,cpu,feat,exec_ in (
        ("rv32im","riscv32-unknown-none-elf","generic-rv32","+m,-c",t.rv32),
        ("thumbv6m","thumbv6m-none-eabi","cortex-m0plus","",t.thumb),
    ):
        tm=llvm.Target.from_triple(triple).create_target_machine(cpu=cpu,features=feat,opt=2,reloc="static",codemodel="small")
        mod=llvm.parse_assembly(ir)
        mod.triple,mod.data_layout=triple,str(tm.target_data)
        mod.verify()
        pp=llvm.create_pass_builder(tm,llvm.create_pipeline_tuning_options(speed_level=2))
        pp.getModulePassManager().run(mod,pp)
        mod.verify()
        obj,asm=tm.emit_object(mod),tm.emit_assembly(mod).encode("ascii")
        (HERE/f"leaf-{name}.s").write_bytes(asm)
        entries={f:t.image(obj,"cm_"+f) for f in (*FN,"cell")}
        stats,pair,ideal_stats=[],defaultdict(list),[]
        for f,w,sc,c,m,n,y,route,p,d,ideal,ex in rows:
            s,mem,sections,relocs=entries[f]
            a,cost=exec_(s,mem,w,(c,m,n))
            assert a==y,(name,f,hex(w),sc,hex(a),hex(y))
            ci=None
            if route!="seam":
                ip,im,*_=entries["cell"]
                v,ci=exec_(ip,im,c,(p,d))
                assert v==ideal,(name,f,hex(w),sc,hex(v),hex(ideal))
                ideal_stats.append(("cell",w,sc,"hit" if v else "miss",ci))
            baseline=old[name,f].get(w)
            stats.append((chart(w,f),w,sc,route,cost))
            if baseline:
                assert ex==baseline[0]
                pair[f,sc].append((route,cost,baseline[1],ci))
            raw.append([name,f,f"{w:08x}",sc,route,cost,ci,baseline[1] if baseline else None])
        pstats={}
        for (f,sc),v in pair.items():
            pstats[f+"/"+sc]={
                "paired_words":len(v),"accepted":sum(r in ("unchanged","adjacent") for r,_,_,_ in v),
                "mean_cell_cost_with_assumed_exact_phase_excluding_seams": (
                    sum(j for *_,j in v if j is not None)/sum(j is not None for *_,j in v)),
                "mean_leaf_cost_including_misses":sum(n for _,n,_,_ in v)/len(v),
                "50_full_exp_or_sigmoid_or_tanh_mean_not_a_leaf_cost":sum(i for _,_,i,_ in v)/len(v),
                "optimistic_leaf_then_replay_50_on_miss_mean_excludes_producer": (
                    sum(n+(i if r in ("ambiguous","seam") else 0) for r,n,i,_ in v)/len(v)),
            }
        results[name]={"elf_sha256":digest(obj),"assembly_sha256":digest(asm),"sections":sections,"reloc":relocs,
                       "normal_paths":summary(t,stats),"ideal_paths":summary(t,ideal_stats),"paired":pstats}
    z=gzip.compress(("".join(json.dumps(r,separators=(",",":"))+"\n" for r in raw)).encode("ascii"),mtime=0)
    (HERE/"target.jsonl.gz").write_bytes(z)
    budgets=HERE.parent/"raw-header/budget.json"
    b=json.loads(budgets.read_bytes())
    report={
        "scope":"raw input and caller-certified E/candidate passed in registers; target ELF counts from entry to output or decline. No production computation, no official C compiler",
        "root_input_gen_excluded":True,"data_or_producer_table_bytes":0,
        "LLVM":llvm.llvm_version_info,"opt":"O2 module + O2 backend",
        "source_sha256":digest((HERE/"kernel.c").read_bytes()),"companion_ir_sha256":digest(ir.encode("ascii")),
        "archived_50_source_sha256":BASE_H,"archive_zip_sha256":ZIP_H,"archive_gzip_sha256":archive_hash,
        "root_replay_source_sha256":TRACE_H,"edited_replay_functions_sha256":extensions,
        "raw_target_gzip_sha256":digest(z),"raw_fields":["ISA","fn","w","scenario","route","leaf_cost","ideal_cost_or_null","archived_full_50_cost_or_null"],
        "raw_header_budget_sha256":digest(budgets.read_bytes()),
        "raw_header_max_extra":{k:v["max_extra_for_ten_percent_full_hit"] for k,v in b["cases"].items()},
        "both_targets":results,"seconds":round(monotonic()-t0,3),
    }
    save(HERE/"target.json",report)
    print(json.dumps({k:v for k,v in report.items() if k!="both_targets"},indent=2))
    for name,p in results.items():
        print(name,p["sections"],p["paired"])


if __name__=="__main__":
    main()
