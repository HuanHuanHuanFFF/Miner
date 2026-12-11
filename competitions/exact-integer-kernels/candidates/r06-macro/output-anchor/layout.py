"""First decision: pay for the RAW residual/round/pack with a free true prefix."""
from collections import Counter, defaultdict
from contextlib import ExitStack
import ctypes as ct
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

from common import HERE,FWD,t,SHA,hx,in_domain,raw,SIGN,LO,HI,B,JBITS,PLO,PHI,isa,build,pinned
from synth import load,pref

U = ct.c_uint32


def bind(lib,n,argc=2):
    f = getattr(lib,n)
    f.argtypes,f.restype = [U]*argc,U
    return f


def weights(w):
    e = (w>>23)&255
    n = 64 if 96<=e<=134 else 4
    k = (w&0x7fffff)//((1<<23)//n)
    if e in (0,255):
        t0 = 0.
    else:
        h = math.ldexp(1.,e-127)/(3*math.sqrt(2))
        t0 = (.9 if w&SIGN else .1)*(math.erfc(h*(1+k/n))-math.erfc(h*(1+(k+1)/n)))
    return (t0,1/(78*n) if 96<=e<=134 else 0.,1/(512*n))


def old_grid():
    d = t.HISTORY.read_bytes()
    assert SHA(d)==t.HASH["history"]
    m = t.HISTORY.with_suffix("").with_suffix(".json").read_bytes()
    z = json.loads(m)
    assert z["scope"]=="custom diagnostic only; no score corpus, hard or seed; optimistic score proxy hard 1, size 0"
    assert z["source_sha256"]["50"]==t.HASH["#50"] and z["raw_sha256"]==SHA(d)
    grid = {a:{} for a in t.ARCH}
    for line in gzip.decompress(d).splitlines():
        a,f,w,v,c = json.loads(line)
        if f=="exp":
            grid[a][int(w,16)] = (int(v,16),c["50"])
    assert all(len(w)==6728 for w in grid.values())
    for a,ws in grid.items():
        expect = z["targets"][a]["lanes"]["exp"]["per_source"]["50"]
        assert all(abs(expect[i]-sum(weights(w)[i]*c for w,(_,c) in ws.items()))<1e-10 for i in range(3))
    assert grid["rv32im"].keys()==grid["thumbv6m"].keys()
    return grid,{"seed":None,"meta_sha256":SHA(m),"gzip_sha256":SHA(d),"kit":z["kit"],
                 "public_50_source_sha256":t.HASH["#50"],"archive_repo_commit":"c7c132f4513e9b87575578536242d787c9d26813"}


def directed(cuts):
    grid = set()
    for s in (0,SIGN):
        grid.update(w|s for w in (0,1,0x7fffff,LO-1,LO,LO+1,HI-2,HI-1,HI,HI+1,
                                  0x7f800000,0x7f800001,0x7fc00042))
    for p in range(PLO,PHI):
        if p%B not in (0,1,63,255,511,767,1022,1023):
            continue
        l,h = cuts[p-PLO],cuts[p-PLO+1]
        grid.update(raw(k) for k in (l-2,l-1,l,l+1,(l+h)//2,h-2,h-1,h) if in_domain(raw(k)))
    return grid


def cond(y,w,p):
    if not in_domain(w):
        assert y==0 and p==0
        return "outside"
    if y==1:
        return "unsure"
    assert (p<<(23-JBITS))<=y<=((p+1)<<(23-JBITS))
    return "binade_carry" if p%B==B-1 and y==((p+1)<<(23-JBITS)) else "hit"


def ratio(costs, sizes):
    b = (HERE.parent/"footprint-budget/result.json").read_bytes()
    base = json.loads(b)["base_total_linked_bytes"]
    logs = Counter()
    spent = {}
    for a,seq in costs.items():
        groups = [[0.]*3 for _ in range(4)]
        for w,r,n,old in seq:
            val = (old,min(old,n) if r>1 else old,n if r>1 else old,n+(0 if r>1 else old))
            for k,h in enumerate(weights(w)):
                for g,x in enumerate(val):
                    groups[g][k] += h*x
        spent[a] = groups
        for x,z in zip(("free_best_word","replace_all_hits","charge_all"),groups[1:]):
            logs[x] += sum(k*math.log(v/u) for k,v,u in zip((.55,.30,.05),z,groups[0]))
    instruction = {x:math.exp(y/6) for x,y in logs.items()}
    scenarios = {}
    for label,size in (("table_only_no_code",{a:B*4 for a in t.ARCH}),
                       ("probe_only_no_other_code_or_fallback",sizes),
                       ("whole_8KiB",{a:8192 for a in t.ARCH}),
                       ("whole_12KiB",{a:12288 for a in t.ARCH})):
        factor = math.prod((1+size[a]/65536)/(1+base[a]/65536) for a in t.ARCH)**.25
        scenarios[label] = {"size_bytes":size,"combined_ratio":{x:y*factor for x,y in instruction.items()}}
    return {"scope":"diagnostic group means, old sigmoid/tanh/Hard/tail held; free prefix in all "
                    "scenarios, footprint for entire new link, not an official score or a general lower bound",
            "grid_weighted_groups_by_target":spent,"instruction_ratios":instruction,
            "size_scenarios":scenarios,"footprint_receipt_sha256":SHA(b)}


def main():
    start = t.stamp(); mark = perf_counter()
    r,cuts,sha = load()
    old,hist = old_grid()  # after log table, integer shape and prefix contract are fixed
    d = isa()
    grid = sorted(old["rv32im"].keys()|directed(cuts))
    packets = {w:pref(w,cuts) for w in grid}
    ir = (HERE/"probe.ll").read_bytes()
    out, corpus, costs, witness = {},[],{},[]
    pinned()
    with TemporaryDirectory(prefix=".oa-cost-",dir=HERE) as temp, ExitStack() as stack:
        work = Path(temp)
        c = build(work)
        stack.callback(t.release,c)
        v = t.compile_dll(work,t.RUNTIME/"template.c","exact")
        stack.callback(t.release,v)
        probe,ref = bind(c,"exp_with_prefix"),bind(v,"eik_exp",1)
        expect = {}
        for w in grid:
            p = packets[w]
            y,tr = probe(w,p),ref(w)
            expect[w] = y
            cat = cond(y,w,p)
            assert y<=1 or y==tr,(hx(w),p,hx(y),hx(tr))
            if p and p%B==B-1 and tr==((p+1)<<(23-JBITS)):
                witness.append([hx(w),p,hx(y),hx(tr),cat])
        match = {}
        for ar,(_,_,_,tracer) in t.ARCH.items():
            elf,asm = t.target_obj(d,ir.decode("ascii"),ar)
            e,mem,sz,rel = d.image(elf,"exp_with_prefix")
            assert sz[".rodata"]==B*4
            b = asm.encode("ascii")
            (HERE/f"gift-{ar}.s").write_bytes(b)
            opcount = sum(ln.strip().split()[0] in ("mul","muls") for ln in asm.splitlines() if ln.strip())
            assert opcount==3
            ccost, instr = defaultdict(Counter),[]
            samples = defaultdict(list)
            for w in grid:
                p = packets[w]
                y,n = getattr(d,tracer)(e,mem,(w,p))
                assert y==expect[w],(ar,hx(w),p,hx(y),hx(expect[w]))
                kind = cond(y,w,p)
                s = "-" if w&SIGN else "+"
                ccost[kind+s][n]+=1
                last = old[ar].get(w)
                if last:
                    assert y<=1 or y==last[0]
                    instr.append((w,y,n,last[1]))
                    if p:
                        samples[s].append((y,n,last[1]))
                corpus.append([ar,hx(w),p,kind,hx(y),n,last[1] if last else None])
            costs[ar] = instr
            assert len(instr)==len(old[ar])
            match[ar] = {}
            for s,z in samples.items():
                ok = [(n,o) for y,n,o in z if y>1]
                match[ar][s] = {"inside":len(z),"hit":len(ok),"faster":sum(n<o for n,o in ok),
                                "hit_mean_probe":sum(n for n,o in ok)/len(ok),
                                "hit_mean_same_word_50":sum(o for n,o in ok)/len(ok),
                                "mean_inside_charged_with_50_refuse_no_transfer":sum(n+(0 if y>1 else o)
                                                                                    for y,n,o in z)/len(z)}
            out[ar] = {"sizes":sz,"relocations":rel,"elf_sha256":SHA(elf),"assembly_sha256":SHA(b),
                       "low_muls":opcount,"instructions":{x:t.slim_hist(z) for x,z in sorted(ccost.items())}}
    trace = "".join(json.dumps(row,separators=(",",":"))+"\n" for row in corpus).encode("ascii")
    z = gzip.compress(trace,mtime=0)
    (HERE/"gift-trace.jsonl.gz").write_bytes(z)
    sizes = {a:sum(v["sizes"].values()) for a,v in out.items()}
    data = {"start":start,"end":t.stamp(),"wall_seconds":perf_counter()-mark,"synth_sha256":sha,
            "driver_sha256":SHA((HERE/"layout.py").read_bytes()),"frozen_decoder_sha256":SHA(t.TRACE.read_bytes()),
            "frozen_helper_sha256":SHA(FWD.read_bytes()),"host_reference_sha256":t.HASH["template.c"],
            "host":{"platform":platform.platform(),"python":sys.version,"cpu":os.getenv("PROCESSOR_IDENTIFIER"),
                    "gcc":sp.check_output([os.environ.get("CC","gcc"),"--version"],text=True).splitlines()[0],
                    "llvm":d.llvm.llvm_version_info},
            "free_inputs":"only true exp output binade and top ten significand bits, in one uint32",
            "scope":"diagnostic 2-argument raw entry with exact prefix gift, actual LLVM companion O2 real ELF,"
                    " not an installed locator, target fallback, pinned Clang, or link",
            "old_development_grid":hist,"native_distinct_pinned_exact_c_checks":len(grid),
            "natural_binade_rounding_carries":witness,"paired":match,"targets":out,
            "conditional_budget":ratio(costs,sizes),
            "trace":{"rows":len(corpus),"raw_sha256":SHA(trace),"gzip_sha256":SHA(z)}}
    (HERE/"layout.json").write_bytes((json.dumps(data,indent=2)+"\n").encode("ascii"))
    for a,v in out.items():
        print(a,v["sizes"],{k:(r["n"],r["min"],r["max"]) for k,r in v["instructions"].items()})
    print(data["paired"]);print(data["conditional_budget"]["size_scenarios"])


if __name__=="__main__":
    main()
