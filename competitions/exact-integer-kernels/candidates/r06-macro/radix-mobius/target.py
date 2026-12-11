"""Same developer-word dual-ISA retirement and whole-pack screening model."""

from collections import defaultdict
import gzip
import importlib.util
import inspect
import json
import math
from time import monotonic
from zipfile import ZipFile

import llvmlite.binding as llvm

from companion import make
from design import FN, HERE, M, data, digest, generate, model, save
from verify import ARCHIVE_SHA, BASE_BYTES, BASE_SHA, R05, archive, build, grid, grid_hash

TRACE = R05 / "quotient-map/trace.py"
TRACE_HASH = "be1bf1d01bd7e237d477ed48516e8caa291603ba90c35a48792a13e781f71421"
STATIC = R05 / "measurement/artifact-48762547013.zip"
STATIC_SHA = "afbbc984892b216edc5cbed46bb5ecb50228f97b14aeea25028e30b74a7dc461"
ISA = ("rv32im","thumbv6m")


def replay_engine():
    assert digest(TRACE.read_bytes())==TRACE_HASH
    s=importlib.util.spec_from_file_location("mb_trace",TRACE)
    t=importlib.util.module_from_spec(s)
    s.loader.exec_module(t)
    thumb=inspect.getsource(t.thumb)
    rv=inspect.getsource(t.rv32)
    mark="        elif h & 0xff00 == 0xb000:"
    assert thumb.count(mark)==1
    thumb=thumb.replace(mark,"""        elif h & 0xff00 == 0xb200:
            k = h >> 6 & 3
            bits = 8 if k & 1 else 16
            a = r[rs] & ((1 << bits) - 1)
            r[rd] = signed(a, bits) & MASK if k < 2 else a
"""+mark)
    mark="                assert f == 0\n                w = u * v"
    assert rv.count(mark)==1
    rv=rv.replace(mark,"                assert f in (0, 3)\n                w = u * v if f == 0 else (u * v) >> 32")
    exec(thumb,vars(t))
    exec(rv,vars(t))
    return t,{"rv32im":digest(rv.encode("ascii")), "thumbv6m":digest(thumb.encode("ascii"))}


def footprint_base():
    assert digest(STATIC.read_bytes())==STATIC_SHA
    with ZipFile(STATIC) as z:
        assert digest(z.read("former-50.c"))==BASE_SHA
        r=z.read("former-50-check.log").strip()
        assert r.startswith(b"PASS ")
        info=json.loads(r[5:])
        assert all(info["bytes"][k]==v for k,v in BASE_BYTES.items())
    return dict(BASE_BYTES)


def weight(f,w):
    e,neg=(w>>23)&255,w>>31
    n=64 if 96<=e<=134 else 4
    j=(w&(M-1))//(M//n)
    typ=0.0
    if 0<e<255:
        lo,hi=math.ldexp(1+j/n,e-127), math.ldexp(1+(j+1)/n,e-127)
        def mass(s):
            v=s*math.sqrt(2)
            return math.erfc(lo/v)-math.erfc(hi/v)
        typ=(0.9 if neg else 0.1)*mass(3) if f=="exp" else .5*(.8*mass(3)+.2*mass(1))
    return typ,(1/(78*n) if 96<=e<=134 else 0.0),1/(512*n)


def avg(x):
    return sum(x)/len(x) if x else None


def pairing(f,tab,observed,manifest_baseline):
    selected=[(w,r,n,tab[w][1]) for w,(r,n) in observed.items() if w in tab]
    assert len(selected)==6728
    inside=[(w,r,n,b) for w,r,n,b in selected if r!="scope"]
    hit=[(w,n,b) for w,r,n,b in inside if r=="hit"]
    assert len(inside)==640
    models={
        "baseline":lambda w,r,n,b:b,
        "free_oracle":lambda w,r,n,b:min(n,b) if r=="hit" else b,
        "charge_all_and_splice_50":lambda w,r,n,b:n+(b if r!="hit" else 0),
        "free_out_of_scope_and_splice_50":lambda w,r,n,b:b if r=="scope" else n+(b if r!="hit" else 0),
        "neutral_outside_inside_unit_cost":lambda w,r,n,b:b if r=="scope" else 1,
    }
    group={k:[0.0,0.0,0.0] for k in models}
    mass=[0.0]*3
    hit_mass=[0.0]*3
    cover=[0.0]*3
    for w,r,n,b in selected:
        for i,x in enumerate(weight(f,w)):
            if r!="scope": mass[i]+=x
            if r=="hit": hit_mass[i]+=x
            cover[i]+=x
            for k,fn in models.items(): group[k][i]+=x*fn(w,r,n,b)
    assert max(abs(v-1) for v in cover)<2e-12
    assert max(abs(a-b) for a,b in zip(group["baseline"],manifest_baseline))<2e-11
    return {
        "scope_pairs":len(inside),"scope_hits":len(hit),
        "hit_probe_mean":avg([n for _,n,b in hit]),"hit_50_same_words_mean":avg([b for _,n,b in hit]),
        "hit_faster_than_50":sum(n<b for _,n,b in hit),
        "scope_50_mean":avg([b for w,r,n,b in inside]),
        "scope_probe_plus_replayed_50_on_miss_mean":avg([n+(b if r!="hit" else 0) for w,r,n,b in inside]),
        "unscored_weight_order":["typical","wide","uniform"],
        "scope_distribution_mass":mass,"hit_distribution_mass_estimate":hit_mass,
        "unscored_weighted_group_means":group,
    }


def score_proxy(targets,base_sizes):
    weights=(.55,.30,.05)
    pairs=[targets[isa]["lanes"][f]["pairing"] for isa in ISA for f in FN]
    def fold(values):
        return math.exp(sum(sum(w*math.log(x) for w,x in zip(weights,p)) for p in values)/len(values))
    old=fold([p["unscored_weighted_group_means"]["baseline"] for p in pairs])
    def size(new):
        return math.prod(((1+new/65536)/(1+base_sizes[isa]/65536))**.25 for isa in ISA)
    rr={}
    for model in ("free_oracle","charge_all_and_splice_50","free_out_of_scope_and_splice_50"):
        k=fold([p["unscored_weighted_group_means"][model] for p in pairs])/old
        rr[model]={"instructions_only_ratio":k, "conditional_ratio_IF_complete_entry_exactly_8192B_both_targets":k*size(8192)}

    def ideal(cost):
        return size(8192)*fold([
            [u+(cost-1)*d for u,d in zip(p["unscored_weighted_group_means"]["neutral_outside_inside_unit_cost"],
                                         p["scope_distribution_mass"])] for p in pairs])/old
    l,h=1.,100.
    assert ideal(l)<.9<ideal(h)
    for i in range(48):
        m=(l+h)/2
        if ideal(m)<=.9: l=m
        else: h=m
    return {
        "scope":"not official score: fixed unscored strata weighted by public Typical/Wide/Uniform distributions; no Hard or tail gain or loss",
        "baseline_whole_fixed_code_tables_B":base_sizes,
        "size_factor_IF_complete_entry_exactly_8192B_both_targets":size(8192),
        "size_factor_IF_impossible_0B_both_targets":size(0),
        "shared_uniform_in_scope_retired_budget_for_proxy_0p90_IF_all_scope_words_hit_and_whole_8192B":l,
        "models":rr,
    }


def main():
    t0=monotonic()
    tab=data()
    src,closed=generate()
    assert src==(HERE/"probe.c").read_bytes() and closed==(HERE/"entry.c").read_bytes()
    base,archive_hash,manifest=archive()
    sizes=footprint_base()
    t,trhs=replay_engine()
    results,raw={},[]
    gs={f:grid(f,tab,65521,base["rv32im"]) for f in FN}
    states={}
    with build(src,closed) as (lib,_):
        for fn,f in enumerate(FN):
            states[f]={}
            ref,entry=getattr(lib,"ref_"+f),getattr(lib,"eik_"+f)
            for w in gs[f]:
                y,route=model(w,fn,tab)
                exact=ref(w)
                assert lib.mb_probe(w,fn)==y and entry(w)==exact
                assert not y or y==exact,(f,hex(w))
                states[f][w]=(y,route,exact)
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    for isa,triple,cpu,fs,replay in (
        ("rv32im","riscv32-unknown-none-elf","generic-rv32","+m,-c",t.rv32),
        ("thumbv6m","thumbv6m-none-eabi","cortex-m0plus","",t.thumb),
    ):
        ll=make(tab,isa=="rv32im")
        tm=llvm.Target.from_triple(triple).create_target_machine(cpu=cpu,features=fs,opt=2,reloc="static",codemodel="small")
        mod=llvm.parse_assembly(ll)
        mod.triple,mod.data_layout=triple,str(tm.target_data)
        mod.verify()
        passbuilder=llvm.create_pass_builder(tm,llvm.create_pipeline_tuning_options(speed_level=2))
        passbuilder.getModulePassManager().run(mod,passbuilder)
        mod.verify()
        elf,asm=tm.emit_object(mod),tm.emit_assembly(mod).encode("ascii")
        (HERE/f"probe-{isa}.s").write_bytes(asm)
        calls={}
        for f in FN:
            start,maps,sec,reloc=t.image(elf,"mb_"+f)
            obs={}; route_calls=defaultdict(list)
            for w,(y,route,ex) in states[f].items():
                v,n=replay(start,maps,w)
                assert v==(y if y else w),(isa,f,hex(w),hex(v),hex(y))
                orig=base[isa][f].get(w)
                assert orig is None or orig[0]==ex
                raw.append([isa,f,f"{w:08x}",route,f"{v:08x}",f"{ex:08x}",n,orig[1] if orig else None])
                obs[w]=(route,n)
                route_calls[route].append((w,v,n))
            calls[f]={"grid_n":len(gs[f]),"grid_le_u32_sha256":grid_hash(gs[f]),
                      "routes":{r:t.aggregate(v) for r,v in route_calls.items()},
                      "pairing":pairing(f, base[isa][f], obs,manifest["targets"][isa]["lanes"][f]["per_source"]["50"])}
        results[isa]={"companion_ir_sha256":digest(ll.encode("ascii")),"elf_sha256":digest(elf),
                      "asm_sha256":digest(asm),"probe_only_sections":sec,"probe_only_total_bytes":sum(sec.values()),
                      "relocations":reloc,"lanes":calls}
    z=gzip.compress(("".join(json.dumps(r,separators=(",",":"))+"\n" for r in raw)).encode("ascii"),mtime=0)
    (HERE/"target.jsonl.gz").write_bytes(z)
    report={
        "scope":"companion ELF from raw input to RNE result or handoff marker with restored original argument; no official C compilation or benchmarking",
        "companion_mode":"3 function-specialized entries sharing tables in one ELF; hardware MULHU on RV32IM, explicit exact C11 limb high product on M0+",
        "cold":"complete diagnostic exact-c closure genuinely runs on native host; target cost below uses archived #50 splice, no additional jump, no cold target size credit",
        "target_full_diagnostic_code_tables_bytes":"UNKNOWN",
        "llvm":llvm.llvm_version_info,"opt":"O2 module + target",
        "probe_c_sha256":digest(src),"closed_diagnostic_source_sha256":digest(closed),
        "archive_frozen_50_source_sha256":BASE_SHA,"archive_zip_sha256":ARCHIVE_SHA,
        "archive_raw_gzip_sha256":archive_hash,"archive_static_zip_sha256":STATIC_SHA,
        "trace_source_sha256":TRACE_HASH,"edited_replay_functions_sha256":trhs,
        "raw_target_trace_gzip_sha256":digest(z),
        "raw_fields":["isa","fn","input","route","elf_result_or_marker","exact_c_result","retired","archived_50_retired_or_null"],
        "paths":results,"whole_pack_engineering_budget":score_proxy(results,sizes),
        "seconds":round(monotonic()-t0,3),
    }
    save(HERE/"target.json",report)
    print(json.dumps(report,indent=2))


if __name__=="__main__":
    main()
