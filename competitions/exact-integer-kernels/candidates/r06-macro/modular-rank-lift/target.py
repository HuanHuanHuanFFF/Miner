"""Retire actual target instructions, then pair to the frozen seedless #50 grid."""
from collections import Counter, defaultdict
from contextlib import ExitStack
import gzip
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from common import (HERE,t,SHA,hx,N,LO,HI,SIGN,SIG_OFF,ARCH,FN,isa,HELPER)
from host import build, read_chart


def geometry(fn, w):
    lower = LO+(SIG_OFF if fn=="sigmoid" else 0)
    return (w&(SIGN-1))-lower


def grid(fn):
    shift = SIG_OFF if fn=="sigmoid" else 0
    out = set()
    for j,w in enumerate(range(LO+shift,HI+shift,N)):
        for u in (0,1,N//4,N//2,N-1,(0x46d9*j+0x3afd)&(N-1)):
            out.update((w+u,w+u+SIGN))
    for w in (0,1,LO+shift-1,HI+shift,HI+shift+1,0x7f800000,0x7f800001,0x7fc00001):
        out.update((w,w+SIGN))
    return out


def classify(fn,w,y,chart):
    x = geometry(fn,w)
    if not 0<=x<HI-LO:
        assert y==0
        return "outside"
    if not chart[x//N]["words"][1]:
        assert y==0
        return "seam"
    assert y!=0
    return "unsure" if y==1 else "hit"


def mean(z):
    return sum(z)/len(z) if z else None


def pairs(z):
    # z consists only of the frozen public developer words within the two
    # different raw domains, grouped by target, function and sign.
    return {f"{a}/{f}{s}": {
        "domain_words":len(seq),
        "hit_words":sum(y>1 for w,y,c,old in seq),
        "hist_status":dict(Counter(st for w,y,c,old in seq
                                   for st in ("hit" if y>1 else "unsure" if y else "seam",))),
        "hit_mean_new":mean([c for w,y,c,old in seq if y>1]),
        "hit_mean_same_word_50":mean([old for w,y,c,old in seq if y>1]),
        "hits_strictly_faster_than_50":sum(y>1 and c<old for w,y,c,old in seq),
        "unsure_or_seam_mean_before_fallback":mean([c for w,y,c,old in seq if y<=1]),
        "mean_50_all_inside":mean([old for w,y,c,old in seq]),
        "mean_probe_plus_same_word_50_on_refuses":mean([c+(old if y<=1 else 0) for w,y,c,old in seq]),
    } for (a,f,s),seq in z.items()}


def budget(old, verdict, footprints):
    bound = json.loads((HERE.parent/"footprint-budget/result.json").read_bytes())
    B = bound["base_total_linked_bytes"]
    cost = {}
    free_log = domain_log = dispatch_log = 0.
    for (a,f),ws in old.items():
        v = ([0.]*3,[0.]*3,[0.]*3,[0.]*3)
        for w,(_,ref) in ws.items():
            y,c,kind = verdict[a,f,w]
            fast = min(c,ref) if y>1 else ref
            splice = c+(ref if y<=1 else 0)
            if kind=="outside": domain_only=ref
            else: domain_only=splice
            for target_cost,m in zip(v,(ref,fast,domain_only,splice)):
                for i,weight in enumerate(t.weight(w)):
                    target_cost[i]+=weight*m
        def agg(z):
            return sum(x*math.log(u/vv) for x,u,vv in zip((.55,.30,.05),z,v[0]))
        free_log += agg(v[1]); domain_log += agg(v[2]); dispatch_log += agg(v[3])
        cost[a+"/"+f] = {"old":v[0],"free_best_word":v[1],"paid_domain_only":v[2],"paid_all":v[3]}
    factors = {"free_individual_selection":math.exp(free_log/6),
               "charge_inside_only":math.exp(domain_log/6),
               "charge_including_outside_probe_dispatch":math.exp(dispatch_log/6)}
    size_scenarios = {"front_only_not_an_actual_full_link":footprints,
                      **{f"full_replace_{size}KiB":{a:size*1024 for a in ARCH} for size in (12,16)}}
    for label,size in size_scenarios.items():
        factor = math.prod((1+size[a]/65536)/(1+B[a]/65536) for a in ARCH)**.25
        size_scenarios[label] = {"size_bytes":size,"size_factor":factor,
                                 "combined_ratio":{m:factor*p for m,p in factors.items()}}
    return {"scope":"seedless dev trace proxy. exp/Hard/tail held; only full-replacement bytes "
                    "count, no evidence of actual full link or official S. "
                    "Same-word #50 is charged after each probe refusal without a new transfer.",
            "ordered_group_names":["typical","wide","uniform"],
            "weighted_mean_by_target_function":cost,"instruction_product_ratio":factors,
            "size_scenarios":size_scenarios}


def main():
    start = t.stamp(); tick = perf_counter()
    ch,binding = read_chart()
    meta = json.loads(t.HISTORY.with_suffix("").with_suffix(".json").read_bytes())
    assert meta["scope"]=="custom diagnostic only; no score corpus, hard or seed; optimistic score proxy hard 1, size 0"
    old = t.history()  # verifies raw hash and #50 source and mean group counts
    module = (HERE/"probe.ll").read_bytes()
    decoder = isa()
    probe_grid = {f:grid(f) for f in FN}
    verdict, z = {}, defaultdict(list)
    results, calls = {}, []
    with TemporaryDirectory(prefix=".mrl-target-",dir=HERE) as temp, ExitStack() as stack:
        lib = build(Path(temp))
        stack.callback(t.release,lib)
        for ar,(_,_,_,run) in ARCH.items():
            elf,asm = t.target_obj(decoder,module.decode("ascii"),ar)
            asm_bytes = asm.encode("ascii")
            (HERE/f"target-{ar}.s").write_bytes(asm_bytes)
            retirement, muls = {}, {}
            for fn in FN:
                name = "mrl_"+fn
                c_probe = t.unary(lib,name)
                entry,image,sz,rel = decoder.image(elf,name)
                emu = getattr(decoder,run)
                block = asm.split(f"\n{name}:\n")[1].split(".Lfunc_end")[0]
                muls[fn] = sum(ln.strip().split()[0] in ("mul","muls")
                               for ln in block.splitlines() if ln.strip())
                assert muls[fn]==3
                h = defaultdict(Counter)
                for w in sorted(probe_grid[fn]|old[ar,fn].keys()):
                    y,n = emu(entry,image,w)
                    assert y==c_probe(w),(ar,fn,hx(w),hx(y),hx(c_probe(w)))
                    kind = classify(fn,w,y,ch["chart"])
                    s = "-" if w&SIGN else "+"
                    h[kind+s][n]+=1
                    prev = old[ar,fn].get(w)
                    if prev:
                        assert y<=1 or y==prev[0],(ar,fn,hx(w),hx(y),hx(prev[0]))
                        verdict[ar,fn,w] = y,n,kind
                        if kind!="outside":z[ar,fn,s].append((w,y,n,prev[1]))
                    calls.append([ar,fn,hx(w),kind,hx(y),n,None if not prev else prev[1]])
                retirement[fn] = {k:t.slim_hist(v) for k,v in sorted(h.items())}
                assert sz[".rodata"]==ch["bytes"]
            results[ar] = {"elf_sha256":SHA(elf),"asm_sha256":SHA(asm_bytes),"sections":sz,
                           "relocations":rel,"actual_static_low_mul_each":muls,
                           "retirement_from_raw_instruction_entry_until_probe_return":retirement}
    raw = "".join(json.dumps(r,separators=(",",":"))+"\n" for r in calls).encode("ascii")
    gz = gzip.compress(raw,mtime=0)
    (HERE/"target-words.jsonl.gz").write_bytes(gz)
    actual = {a:sum(v["sections"].values()) for a,v in results.items()}
    checkout = {"start":start,"end":t.stamp(),"wall_seconds":perf_counter()-tick,"chart_sha256":binding,
                "frozen_probe_ll_sha256":SHA(module),"host_driver_sha256":SHA((HERE/"host.py").read_bytes()),
                "target_driver_sha256":SHA((HERE/"target.py").read_bytes()),
                "historical_grid":{"seed":None,"meta_sha256":SHA(t.HISTORY.with_suffix("").with_suffix(".json").read_bytes()),
                                   "gzip_sha256":t.HASH["history"],"repo_commit":"c7c132f4513e9b87575578536242d787c9d26813",
                                   "kit":meta["kit"],"public50_source_sha256":t.HASH["#50"]},
                "size_baseline_sha256":SHA((HERE.parent/"footprint-budget/result.json").read_bytes()),
                "helper_sha256":SHA(HELPER.read_bytes()),"decoder_base_sha256":SHA(t.TRACE.read_bytes()),
                "llvm":decoder.llvm.llvm_version_info,"scope":"LLVM companion O2 ELF actually interpreted, "
                    "not pinned Clang, QEMU, integrated target fallback, or a linked entry",
                "targets":results,"paired_domain":pairs(z),"whole_budget_proxy":budget(old,verdict,actual),
                "trace":{"rows":len(calls),"raw_sha256":SHA(raw),"gzip_sha256":SHA(gz)}}
    (HERE/"target.json").write_bytes((json.dumps(checkout,indent=2)+"\n").encode("ascii"))
    for ar,v in results.items():
        print(ar,v["sections"],
              {f:{k:(c["n"],c["min"],c["max"]) for k,c in r.items()}
               for f,r in v["retirement_from_raw_instruction_entry_until_probe_return"].items()})
    print(json.dumps({"paired":checkout["paired_domain"],"budget":checkout["whole_budget_proxy"]["instruction_product_ratio"]},indent=2))


if __name__=="__main__":
    main()
