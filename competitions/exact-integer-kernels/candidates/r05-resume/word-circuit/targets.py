"""Count emitted RV32IM/M0+ probe instructions; never load any score/holdout set."""

import argparse
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
import subprocess
import types

import llvmlite
import llvmlite.binding as llvm

from host import checked_c, native, work_area
from research import HERE, H, MISS, REFS, generate, llvm_func, read_ref, sha

TRACE = HERE.parent/"quotient-map/trace.py"   # Existing strict leaf-ELF interpreter.
PROFILE = (HERE.parent/"measurement/run-48749518373/eik-r03-90m-48749518373"
           /"r05-wide-profile.jsonl.gz")      # Existing exploratory grid, not compare.json.
CONFIG = {
    "rv32im": ("riscv32-unknown-elf", "generic-rv32", "+m,-c",
              ["--target=riscv32-unknown-elf", "-march=rv32im", "-mabi=ilp32"], "rv32"),
    "thumbv6m": ("thumbv6m-none-eabi", "cortex-m0plus", "",
                ["--target=thumbv6m-none-eabi", "-mcpu=cortex-m0plus", "-mthumb"], "thumb"),
}


def extra_grid(proof):
    out = set()
    for e in range(-31, 9):
        for s in range(2):
            for m in range(128):
                k = m*(H//128)
                for f in (k, k+21973, k+H//128-1):
                    out.add((s << 31) | ((e+127)*H+f))
    for p in list(proof["tanh_positive_cuts"]) + [proof["tanh_tree_end_exclusive"],
                                               "3a000000", "33800000", "00000001"]:
        w = int(p, 16)
        for sign in (0, 1 << 31):
            for delta in (-1, 0, 1):
                out.add(sign | (w+delta))
    out.update((0x007fffff, 0x00800000, 0x807fffff, 0x80800000,
                0x7f800000, 0xff800000, 0x7f800001, 0xffc00001, 0xffffffff))
    return sorted(out)


def historical(no_baseline):
    bins = defaultdict(dict)
    if no_baseline:
        return bins, None
    raw = PROFILE.read_bytes()
    meta = json.loads(PROFILE.with_suffix("").with_suffix(".json").read_text())
    assert meta["schema"] == "EIK-r04-exponent-grid-v1" and meta["source_sha256"]["base"] == REFS["#50"][1]
    for row in gzip.decompress(raw).splitlines():
        target, fn, e, sign, word, ys = json.loads(row)
        if target in CONFIG and fn in ("tanh", "sigmoid"):
            word = int(word, 16)
            assert sign == word >> 31 and (word >> 23 & 255) == e+127
            assert word not in bins[target, fn]
            want, count = ys["base"]
            bins[target, fn][word] = (want, count)
    return bins, sha(raw)


def isa():
    # Read-only reuse. Widen the strict Thumb subset for the one extension
    # instruction family this probe emits; extend neither inputs nor oracle.
    source = TRACE.read_text(encoding="utf-8")
    marker = "        elif h & 0xf800 == 0x4800:"
    assert source.count(marker) == 1
    insert = """        elif h & 0xff00 == 0xb200:
            k = h >> 6 & 3
            bits = (16, 8, 16, 8)[k]
            a = r[rs] & ((1 << bits) - 1)
            r[rd] = (signed(a, bits) & MASK) if k < 2 else a
"""
    module = types.ModuleType("leaf_isa")
    exec(compile(source.replace(marker, insert+marker), str(TRACE), "exec"), module.__dict__)
    return module


def hist(counts):
    if not counts:
        return None
    n = sum(counts.values())
    return dict(n=n, min=min(counts), mean=sum(x*n for x, n in counts.items())/n,
                max=max(counts), histogram=dict(sorted(counts.items())))


def trace_one(machine, elf, tag, infer, program, grid, baselines):
    call = getattr(machine, CONFIG[tag][4])
    start, maps, sizes, reloc = machine.image(elf, program)
    fn = program.split("_")[1]
    sections, by_exp, delta = defaultdict(Counter), defaultdict(Counter), defaultdict(Counter)
    baseline = defaultdict(Counter)
    rows = []
    for w in set(grid).union(baselines[tag, fn]):
        expected = infer[program](w)
        actual, n = call(start, maps, w)
        assert actual == expected, (tag, program, hex(w), hex(actual), hex(expected))
        e = (w >> 23 & 255)-127
        if expected == MISS:
            lane = "miss"
        elif (fn == "tanh" and expected == w) or (fn == "sigmoid" and e < -24):
            lane = "tiny_or_identity"
        else:
            lane = "active"
        sections[lane][n] += 1
        by_exp[e, lane][n] += 1
        base = baselines[tag, fn].get(w)
        if base is not None and lane != "miss":
            y, b = base
            assert y == actual, (tag, program, hex(w), hex(actual), hex(y))
            baseline[lane][b] += 1
            baseline["hit"][b] += 1
            delta[lane][n-b] += 1
            delta["hit"][n-b] += 1
        rows.append([tag, program, f"{w:08x}", f"{actual:08x}", n, base])
    hits = sections["tiny_or_identity"] + sections["active"]
    return {"elf_sha256": sha(elf), "sections_for_full_probe_object": sizes,
            "text_relocations": reloc, "miss": hist(sections["miss"]),
            "hit": hist(hits), "active": hist(sections["active"]),
            "tiny_or_identity": hist(sections["tiny_or_identity"]),
            "exponents": {f"{e}:{lane}": hist(by_exp[e, lane]) for e, lane in sorted(by_exp)},
            "#50_same_word_counts": {k: hist(v) for k, v in sorted(baseline.items())},
            "delta_vs_older_pinned_#50": {k: hist(v) for k, v in sorted(delta.items())}}, rows


def budget(all_targets, proof):
    d = {}
    for tag, variants in all_targets.items():
        for name, data in variants.items():
            fn = name.split("_")[1]
            cut = (0x3a000000 if fn == "sigmoid" else int(
                proof["tanh_pair_end_exclusive" if name.endswith("_pair") else
                      "tanh_tree_end_exclusive"], 16))
            top, rem = divmod(cut, H)
            exp_fraction = ((top-127+31) + rem/H)/40
            # Conditional diagnostic: exact geometric mass under uniform
            # e in [-31,8] and uniform mantissa, not the score draws.
            d.setdefault(name, {})[tag] = {
                "all_observed_hits_at_most_10": data["hit"]["max"] <= 10,
                "active_hits_at_most_10": data["active"]["max"] <= 10,
                "nominal_wide_fraction": exp_fraction,
            }
    for spec in d.values():
        spec["both_targets_at_most_10_on_hits"] = all(
            spec[tag]["all_observed_hits_at_most_10"] for tag in CONFIG)
    return d


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--clang", help="optional path to an actual Clang C frontend, not used by default")
    p.add_argument("--no-historical", action="store_true")
    p.add_argument("--synth", action="store_true", help="verify the emitted tree winners on the development grid")
    a = p.parse_args()
    src = checked_c()
    _, programs, proof = generate()
    if a.synth:
        from synth import generated_c, selected
        src = HERE/"synthesized.c"
        census = json.loads((HERE/"synth-receipt.json").read_text())
        programs = selected(census)
        assert src.read_bytes() == generated_c(programs).encode("ascii")
        assert sha(src.read_bytes()) == census["c_sha256"]
    baselines, profilesha = historical(a.no_historical)
    grid = extra_grid(proof)
    machine = isa()
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    result = {"source_sha256": sha(src.read_bytes()), "seed": None, "proof": proof,
              "llvmlite": llvmlite.__version__, "llvm": llvm.llvm_version_info,
              "source_route": "Clang C frontend" if a.clang else
                  "same expression/branch nodes emit C and IR; LLVM O2 then actual ELF; not pinned C frontend",
              "count_route": "strict leaf interpreter + Thumb SXTH/SXTB/UXTH/UXTB; "
                             "entry through return incl dispatch/literals; no fallback",
              "interpreter_sha256": sha(TRACE.read_bytes()), "#50_exploratory_profile_sha256": profilesha,
              "grid": "three fixed offsets in each of 128 strata per signed exponent -31..8; cuts±1; specials",
              "extra_grid_words": len(grid), "targets": {}}
    full_rows = []
    flavor = ("-synth" if a.synth else "") + ("-clang" if a.clang else "")
    with work_area() as (work, env), native(work, env, "probe", programs, probe=src) as infer:
        if a.clang:
            result["clang_version"] = subprocess.check_output([a.clang, "--version"], text=True,
                                                               env=env).splitlines()[0]
        for tag, (triple, cpu, features, archflags, _) in CONFIG.items():
            if a.clang:
                common = [a.clang, *archflags, "-std=c11", "-O2", "-ffreestanding",
                          "-fno-builtin", "-ftrivial-auto-var-init=zero", "-fno-unwind-tables",
                          "-include", str(read_ref("header")), str(src)]
                obj, asm = work/"probe.o", work/"probe.s"
                for opt, dst in (("-c", obj), ("-S", asm)):
                    subprocess.run(common+[opt, "-o", str(dst)], check=True, cwd=work, env=env)
                elf, assembly = obj.read_bytes(), asm.read_text()
            else:
                text = "\n".join(llvm_func(name, tree) for name, tree in programs.items())
                mod = llvm.parse_assembly(text)
                tm = llvm.Target.from_triple(triple).create_target_machine(
                    cpu=cpu, features=features, opt=2, reloc="static", codemodel="small")
                mod.triple, mod.data_layout = triple, str(tm.target_data)
                mod.verify()
                pb = llvm.create_pass_builder(tm, llvm.create_pipeline_tuning_options(speed_level=2))
                pb.getModulePassManager().run(mod, pb)
                elf, assembly = tm.emit_object(mod), tm.emit_assembly(mod)
            (HERE/f"layout{flavor}-{tag}.s").write_text(
                assembly, encoding="ascii", newline="\n")
            per_target = {}
            for name in programs:
                datum, rows = trace_one(machine, elf, tag, infer, name, grid, baselines)
                per_target[name] = datum
                full_rows.extend(rows)
            result["targets"][tag] = per_target
    result["cost_gate"] = budget(result["targets"], proof)
    raw = b"".join(json.dumps(row, separators=(",", ":")).encode("ascii")+b"\n"
                   for row in sorted(full_rows))
    result["raw_trace_rows"], result["raw_trace_uncompressed_sha256"] = len(full_rows), sha(raw)
    (HERE/f"target-trace{flavor}.jsonl.gz").write_bytes(gzip.compress(raw, mtime=0))
    (HERE/f"target-receipt{flavor}.json").write_text(json.dumps(result, indent=2)+"\n",
                                                   encoding="ascii", newline="\n")
    for tag, variants in result["targets"].items():
        for name, row in variants.items():
            print(tag, name, "hit", row["hit"], "active", row["active"],
                  "delta", row["delta_vs_older_pinned_#50"].get("hit"))
    print(result["cost_gate"])


if __name__ == "__main__":
    main()
