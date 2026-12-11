"""Exhaust the ordered tiny-tanh branch/carry tree grammar, with both backends."""

from collections import Counter
from functools import lru_cache
import json

import llvmlite.binding as llvm

from research import HERE, H, MISS, TAN_HI, branch, c_func, let, llvm_func, op, ret, seq, sha, tanh_cuts
from targets import CONFIG, isa


def make_grammar(cuts):
    gate = [2*c for c in cuts]

    @lru_cache(None)
    def variants(l, r):
        if l+1 == r:
            return (seq(ret(MISS if l == len(cuts) else op("sub", "w", l))),)
        out = []
        # Last level is the miss, never coerce it into a decrement.
        if l+2 == r and r <= len(cuts):
            c = gate[l]
            out.extend((
                seq(ret(op("sub", op("sub", "w", l), op("uge", "a", c)))),
                seq(ret(op("add", op("sub", "w", l+1), op("ult", "a", c)))),
                seq(ret(op("sub", op("sub", "w", l),
                           op("lshr", op("sub", c-1, "a"), 31)))),
            ))
        for k in range(l+1, r):
            out.extend(seq(branch("a", gate[k-1], y, z))
                       for y in variants(l, k) for z in variants(k, r))
        return tuple(out)

    a = let("a", op("shl", "w", 1))
    return [seq(a, *tree) for tree in variants(0, len(cuts)+1)]


def build(programs, config):
    triple, cpu, features, _, _ = config
    body = "\n".join(llvm_func(k, x) for k, x in programs.items())
    mod = llvm.parse_assembly(body)
    tm = llvm.Target.from_triple(triple).create_target_machine(
        cpu=cpu, features=features, opt=2, reloc="static", codemodel="small")
    mod.triple, mod.data_layout = triple, str(tm.target_data)
    mod.verify()
    pb = llvm.create_pass_builder(tm, llvm.create_pipeline_tuning_options(speed_level=2))
    pb.getModulePassManager().run(mod, pb)
    return tm.emit_object(mod), tm.emit_assembly(mod)


def anchors(cuts):
    ends = [0, *cuts, 1 << 31]
    # Critically, do not use any #50 timing or any scored inputs to select
    # tree topology. Only full-interval semantic labels and codegen counts.
    for j, (l, r) in enumerate(zip(ends, ends[1:])):
        if j < len(cuts):
            vals = (l, l+1, (l+r)//2, r-2, r-1)
        else:
            vals = (l, l+1, 0x3f800000, 0x40400000, 0x7f800000, 0x7fc00000, r-1)
        yield [(w | s, MISS if j == len(cuts) else ((w | s)-j))
               for w in vals for s in (0, 1 << 31)]


def wide_weights(cuts):
    weights = []
    for l, r in zip([0, *cuts], [*cuts, 1 << 31]):
        mass = sum(max(0, min(r, (e+128)*H)-max(l, (e+127)*H))
                   for e in range(-31, 9))
        weights.append(mass/(40*H))
    return weights


def generated_c(programs):
    text = "/* Generated, exact on |x|<2^-10. Sentinel 0xffffffff outside. */\n\n"
    return text + "\n".join(c_func(key, val) for key, val in programs.items())


def selected(receipt):
    cuts = [int(x, 16) for x in receipt["segment_starts_abs_words"][1:]]
    specs = make_grammar(cuts)
    return {name: specs[int(row["tree_order_index"].rsplit("_", 1)[1])]
            for name, row in receipt["results"].items()}


def evaluate(cuts, programs):
    probe = list(anchors(cuts))
    machine = isa()
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    outcomes = {k: {} for k in programs}
    for target, config in CONFIG.items():
        elf, _ = build(programs, config)
        call = getattr(machine, config[4])
        for k, v in programs.items():
            start, maps, _, _ = machine.image(elf, k)
            counts = []
            for segment in probe:
                hist = Counter()
                for w, want in segment:
                    got, n = call(start, maps, w)
                    assert got == want, (k, target, hex(w), hex(got), hex(want))
                    hist[n] += 1
                counts.append(dict(sorted(hist.items())))
            outcomes[k][target] = counts
    return outcomes


def main():
    cuts, _ = tanh_cuts()
    cuts = [x for x, _ in cuts]+[TAN_HI]
    specs = {f"wc_circuit_{j}": p for j, p in enumerate(make_grammar(cuts))}
    vals = evaluate(cuts, specs)
    wts = wide_weights(cuts)

    def worsts(name):
        return [max(v) for v in zip(
            *[[max(b) for b in bins] for bins in vals[name].values()])]

    def wide_lower(name):
        # Make the comparison friendly to high acceptance: miss is counted
        # up to the sentinel return only, not the actual fallback.
        return sum(sum(p*min(b) for p, b in zip(wts, bins))
                   for bins in vals[name].values()) / len(CONFIG)

    def prefix(name):
        for i, v in enumerate(worsts(name)[:-1]):
            if v > 10:
                return i
        return len(cuts)

    def minmax(name):
        return max(worsts(name)[:-1]), wide_lower(name)

    def trade(name):
        return wide_lower(name), max(worsts(name)[:-1])

    best = {
        "max_hit_first": min(specs, key=minmax),
        "wide_proxy_first": min(specs, key=trade),
        "ten_instruction_prefix_first": min(specs, key=lambda n: (-prefix(n), *minmax(n))),
    }
    rows = {}
    for tag, chosen in best.items():
        key = f"wc_tanh_{tag}"
        rows[key] = {"tree_order_index": chosen, "worst_cost_both_per_segment": worsts(chosen),
                     "uniform_exponent_proxy_mean_including_miss_sentinel": wide_lower(chosen),
                     "prefix_end_exclusive": f"{cuts[prefix(chosen)-1]:08x}" if prefix(chosen) else None,
                     "measured_anchors": vals[chosen]}
    out = {"seed": None, "grammar_circuits": len(specs), "source": "shared C/IR nodes then LLVM O2 ELF",
           "score": "not evaluated", "selection_uses_no_baseline_timing": True,
           "all_full_winners_at_most_10": any(max(worsts(n)[:-1]) <= 10 for n in specs),
           "all_circuits_minimum_worst_hit_per_target": {
              t: min(max(max(b) for b in d[t][:-1]) for d in vals.values()) for t in CONFIG},
           "paired_minimum_worst_hit": min(max(worsts(n)[:-1]) for n in specs),
           "segment_starts_abs_words": [f"{x:08x}" for x in [0, *cuts]],
           "results": rows}
    text = generated_c(selected(out))
    out["c_sha256"] = sha(text.encode("ascii"))
    (HERE/"synthesized.c").write_text(text, encoding="ascii", newline="\n")
    (HERE/"synth-receipt.json").write_text(json.dumps(out, indent=2)+"\n",
                                          encoding="ascii", newline="\n")
    print(json.dumps({k: v for k, v in out.items() if k != "results"}, indent=2))
    for name, row in rows.items():
        print(name, row["worst_cost_both_per_segment"], row["prefix_end_exclusive"])


if __name__ == "__main__":
    main()
