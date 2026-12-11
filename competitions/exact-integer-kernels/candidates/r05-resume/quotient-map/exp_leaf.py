"""Independent rank + midpoint tests for negative exp, 1 <= |x| < 2.

python -B exp_leaf.py                  # all words + both target measurements
python -B exp_leaf.py --native-only    # full host differential, no llvmlite
python -B exp_leaf.py --keep-build      # retain the exact C, IR, asm and ELF

This uses only the analytic table from product_probe, never reference rank
as an input to the kernel. A small unsigned program is emitted to BOTH
integer C11 and LLVM IR. The latter feeds the existing ELF ISA tracer.
"""

import argparse
import ctypes as ct
import gzip
import json
from pathlib import Path
import struct
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

import numpy as np

from product_probe import shared_lattice
from quotient import (DLL, HEADER, HEADER_SHA, HERE, N, PARENT, PARENT_SHA, PTR, TEMPLATE,
                      TEMPLATE_SHA, gcc, get_oracle, ptr, sha)


START, END = 0xbf800000, 0xc0000000
S = 1 << 31
VARS = ("coarse", "cut", "reuse")
U32 = 1 << 32
AWAY = (0, 0x80000000, START-1, END, 0x3f800000, 0x3fffffff,
        0x7f800001, 0x7f800000, 0xff800000, 0xffffffff)
SYMBOLS = {"lshr": ">>", "shl": "<<", "and": "&", "mul": "*", "add": "+", "sub": "-",
           "ne": "!=", "ugt": ">", "ult": "<"}
CMP = {"ne", "ugt", "ult"}


class Program:
    """One typed arithmetic/guard source for both emitters; no C/IR drift."""
    def __init__(self, variant):
        self.name = f"leaf_{variant}"
        self.ops = []
        self.names = {"x"}
        self.conds = set()
        self.out = None

    def let(self, name, op, a, b=None):
        assert name not in self.names and op in SYMBOLS.keys() | {"load", "bit"}
        assert all(isinstance(v, int) or v in self.names for v in (a, b) if v is not None)
        self.ops.append((name, op, a, b))
        self.names.add(name)
        if op in CMP:
            self.conds.add(name)
        if op == "bit":
            assert a in self.conds and b is None
        return name

    def guard(self, p, reject):
        assert p in self.conds
        self.ops.append((None, "guard", p, reject))

    def c(self):
        def cv(v):
            return f"{v}u" if isinstance(v, int) else v

        out = [f"uint32_t {self.name}(uint32_t x)", "{"]
        for name, op, a, b in self.ops:
            if op == "guard":
                out.append(f"    if ({a}) return {cv(b)};")
            elif op == "load":
                out.append(f"    uint32_t {name} = anchors[{a}];")
            elif op == "bit":
                out.append(f"    uint32_t {name} = {a};")
            else:
                out.append(f"    uint32_t {name} = {cv(a)} {SYMBOLS[op]} {cv(b)};")
        out += [f"    return {self.out};", "}", ""]
        return "\n".join(out)

    def ir(self):
        def v(a):
            return str(a) if isinstance(a, int) else f"%{a}"

        out = [f"define dso_local i32 @{self.name}(i32 %x) {{", "entry:"]
        guards = 0
        for name, op, a, b in self.ops:
            if op == "guard":
                out += [f"  br i1 %{a}, label %rej{guards}, label %pass{guards}",
                        f"rej{guards}:", f"  ret i32 {b}", f"pass{guards}:"]
                guards += 1
            elif op == "load":
                out += [f"  %{name}_addr = getelementptr inbounds [2048 x i32], ptr @anchors, i32 0, i32 %{a}",
                        f"  %{name} = load i32, ptr %{name}_addr, align 4"]
            elif op == "bit":
                out.append(f"  %{name} = zext i1 %{a} to i32")
            else:
                cmd = f"icmp {op}" if op in CMP else op
                out.append(f"  %{name} = {cmd} i32 {v(a)}, {v(b)}")
        out += [f"  ret i32 %{self.out}", "}", ""]
        return "\n".join(out)


def program(variant):
    p = Program(variant)
    f = p.let
    f("ex", "lshr", "x", 23)
    p.guard(f("outside", "ne", "ex", 383), 0)
    f("m", "and", "x", N-1)
    f("index", "lshr", "m", 12)
    f("lo", "and", "x", 4095)
    f("p0", "load", "index")
    # F = v/8192 approximates p0*(lo/2^23), missing <0.5 Q31 units.
    f("p_hi", "lshr", "p0", 10)
    f("v", "mul", "p_hi", "lo")
    f("d", "lshr", "v", 13)
    f("dlo", "mul", "d", "lo")
    if variant == "reuse":
        # Keep 13 fraction bits through the same product used in rank and guard.
        f("corr", "lshr", "dlo", 11)
        f("drop", "sub", "v", "corr")
        f("drop_floor", "lshr", "drop", 13)
        f("q", "sub", "p0", "drop_floor")  # ceil(P estimate); tie guard below
    else:
        f("corr", "lshr", "dlo", 24)
        f("line", "sub", "p0", "d")
        f("q", "add", "line", "corr")      # P in (q-3, q+2)
    f("bank", "lshr", "q", 29)             # 0: ulp 32, 1: ulp 64 (Q31 units)
    f("s", "add", "bank", 5)
    f("exp_bias", "add", "bank", 123)
    f("word_base", "shl", "exp_bias", 23)
    f("half", "shl", 16, "bank")
    if variant == "cut":
        # A nearest-cut comparison to the *independently* guessed cell.
        f("floor_rank", "lshr", "q", "s")
        f("gridpoint", "shl", "floor_rank", "s")
        f("mid", "add", "gridpoint", "half")
        f("sum", "add", "p0", "mid")
        f("sum_hi", "lshr", "sum", 11)
        f("product", "mul", "sum_hi", "lo")
        f("delta", "sub", "p0", "mid")
        f("scaled_delta", "shl", "delta", 13)
        f("diff", "sub", "scaled_delta", "product")  # signed window, modulo 2^32
        f("window", "add", "diff", 63)
        p.guard(f("uncertain", "ult", "window", 12351), 1)
        f("upper", "bit", f("on_upper_side", "ult", "diff", 0x80000000))
        f("rank", "add", "floor_rank", "upper")
    elif variant == "reuse":
        f("p0h", "add", "p0", "half")
        f("p0h_ticks", "shl", "p0h", 13)
        f("phase_all", "sub", "p0h_ticks", "drop")
        f("tick_exp", "add", "s", 13)
        f("step", "shl", 1, "tick_exp")
        f("mask", "sub", "step", 1)
        f("phase", "and", "phase_all", "mask")
        f("window", "sub", "phase", 12544)
        f("width", "sub", "step", 12672)
        p.guard(f("uncertain", "ugt", "window", "width"), 1)
        f("q_half", "add", "q", "half")
        f("round_bias", "sub", "q_half", 1)
        f("rank", "lshr", "round_bias", "s")
    elif variant == "coarse":
        f("round_bias", "add", "q", "half")
        f("step", "shl", 1, "s")
        f("mask", "sub", "step", 1)
        f("phase", "and", "round_bias", "mask")
        f("window", "sub", "phase", 3)
        f("width", "sub", "step", 5)
        p.guard(f("uncertain", "ugt", "window", "width"), 1)
        f("rank", "lshr", "round_bias", "s")
    else:
        raise ValueError(variant)
    p.out = f("result", "add", "rank", "word_base")
    return p


def audit_bounds(rows):
    """The finite range arithmetic used by the general proof, all inequalities exact."""
    low, high = min(rows), max(rows)
    assert (high >> 10)*4095 < U32
    max_d = (high >> 10)*4095 >> 13
    assert max_d*4095 < U32
    # Reuse: max F*z^2 < 390000/2^24 < 1/32, and the upper error < 1/64.
    assert max_d+1 < 390_000 and 32*390_000 < 1 << 24
    assert high*128 < (12 << 33)
    assert 1 + 2 + 64 < 128  # measured in 1/8192 units (strict inequalities)
    # Both guessed P's are positive, with q>>29 in {0,1}.
    assert 1 << 28 < low-max_d-3 and high+2 < 1 << 30
    # Exact midpoint difference is at most 32 Q from the guess on either bank.
    assert ((2*high+32) >> 11)*4095 < U32
    # max high factor times bound (1+z)*t^3/12 is <1/128 Q.
    assert high*4097*128 < ((12 << 33) << 12)
    return {"p0_min": low, "p0_max": high, "v_max": (high >> 10)*4095,
            "d_max": max_d, "dlo_max": max_d*4095, "cut_product_upper": ((2*high+32)>>11)*4095}


def write_sources(build, rows):
    c_tab = ("/* Generated by exp_leaf.py. 0 = range miss, 1 = unresolved. */\n"
             "static const uint32_t anchors[2048] = {\n" +
             "".join("    " + ", ".join(f"{v}u" for v in rows[i:i+8]) + ",\n" for i in range(0, len(rows), 8)) +
             "};\n\n")
    ir_tab = "@anchors = internal unnamed_addr constant [2048 x i32] [" + ", ".join(f"i32 {v}" for v in rows) + "], align 4\n\n"
    for variant in VARS:
        p = program(variant)
        (build / f"{variant}.c").write_text(c_tab+p.c(), encoding="ascii", newline="\n")
        (build / f"{variant}.ll").write_text(ir_tab+p.ir(), encoding="ascii", newline="\n")


def c_oracle(build, source, out_stem, exact=False):
    lib = build / (out_stem + DLL)
    args = ("-ffreestanding", "-fno-builtin", "-include", HEADER) if exact else ("-DEIK_SEL=1", "-include", "stdint.h")
    gcc(build, *args, source, HERE / "sweep.c", "-o", lib)
    return get_oracle(ct.CDLL(str(lib)))


def first_where(arr):
    ix = np.flatnonzero(arr)
    return f"0x{START+int(ix[0]):08x}" if len(ix) else None


def exact_audit(build, ref, extra):
    assert sha(TEMPLATE) == TEMPLATE_SHA and sha(HEADER) == HEADER_SHA
    exact = c_oracle(build, TEMPLATE, "exact_leaf", exact=True)
    val = ct.c_uint32()
    grid = {x+j for x in range(START, END, 1024) for j in (0, 511, 1023)}
    # All 65 words around the actual binary32 input binade-output seam.
    seam = 0xbfb17218
    grid |= set(range(seam-32, seam+33)) | extra
    for x in sorted(grid):
        exact(4, x, 1, ct.byref(val))
        assert int(ref[x-START]) == 0x7f800000-val.value
    return {"with_exact_c": len(grid), "mismatch": 0, "template_sha256": TEMPLATE_SHA,
            "header_sha256": HEADER_SHA}


def trace_targets(build, outs, audit):
    from trace import aggregate, image, llvm, rv32, thumb

    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    # Fixed endpoints plus a different, deterministic offset in each stratum.
    grid = sorted({START+i*2048+j for i in range(4096)
                   for j in (0, 2047, (i*977+503) & 2047)})
    targeted = sorted(audit-set(grid))
    results = {"llvm": llvm.llvm_version_info,
               "kind": "same unsigned probe emitted as C11 and LLVM IR; ISA trace of ELF32, no pinned clang/QEMU",
               "grid": "every 2048-word stratum, offsets 0, 2047, (977*i+503)&2047 (deduplicated)",
               "n_grid": len(grid), "n_directed_extra": len(targeted), "n_range_miss": len(AWAY),
               "order": "strata grid, directed path examples, range misses; one pass per variant/arch",
               "grid_sha256": sha(struct.pack(f"<{len(grid+targeted)+len(AWAY)}I", *grid, *targeted, *AWAY)),
               "targets": {}}
    archive = bytearray()
    for variant in VARS:
        ir = (build / f"{variant}.ll").read_text(encoding="ascii")
        results["targets"][variant] = {}
        for arch, triple, cpu, feats, run in (
            ("rv32im", "riscv32-unknown-elf", "generic-rv32", "+m,-c", rv32),
            ("thumbv6m", "thumbv6m-none-eabi", "cortex-m0plus", "", thumb),
        ):
            tm = llvm.Target.from_triple(triple).create_target_machine(
                cpu=cpu, features=feats, opt=2, reloc="static", codemodel="small")
            mod = llvm.parse_assembly(ir)
            mod.triple = triple
            mod.data_layout = str(tm.target_data)
            mod.verify()
            pto = llvm.create_pipeline_tuning_options(speed_level=2)
            pb = llvm.create_pass_builder(tm, pto)
            pb.getModulePassManager().run(mod, pb)
            asm, obj = tm.emit_assembly(mod), tm.emit_object(mod)
            (build / f"{variant}-{arch}.s").write_text(asm, encoding="ascii")
            (build / f"{variant}-{arch}.o").write_bytes(obj)
            start, maps, sizes, relocs = image(obj, f"leaf_{variant}")
            whole, good, undecided, directed, away = [], [], [], [], []
            for i, x in enumerate(grid + targeted + list(AWAY)):
                y, count = run(start, maps, x)
                valid = START <= x < END
                expect = int(outs[variant][x-START]) if valid else 0
                assert y == expect, f"{variant} {arch} {x:08x}: {y:08x} != {expect:08x}"
                if i < len(grid):
                    whole.append((x,y,count))
                    (good if y > 1 else undecided).append((x,y,count))
                else:
                    (directed if valid else away).append((x,y,count))
            raw = b"".join(struct.pack("<III", *row) for row in whole + directed + away)
            off = len(archive)
            archive.extend(raw)
            results["targets"][variant][arch] = {
                "triple": triple, "cpu": cpu, "features": feats, "text_relocs": relocs,
                "size_by_section": sizes, "code_and_table_bytes": sum(sizes.values()),
                "elf_sha256": sha(obj), "asm_sha256": sha(asm.encode("ascii")), "mismatch": 0,
                "trace_sha256": sha(raw), "raw_offset_bytes": off, "raw_bytes": len(raw),
                "all_domain_grid": aggregate(whole), "accepted": aggregate(good),
                "unresolved": aggregate(undecided), "outside_guard": aggregate(away),
                "extra_path_examples": aggregate(directed) if directed else None,
            }
            desc = results["targets"][variant][arch]
            print(f"{variant} {arch}: hit {desc['accepted']['mean']:.3f}, "
                  f"undecided {desc['unresolved']['mean']:.3f}, out {desc['outside_guard']['mean']:.3f}",
                  file=sys.stderr, flush=True)
    gz = gzip.compress(archive, mtime=0)
    (HERE / "exp-leaf-traces.bin.gz").write_bytes(gz)
    results["archive"] = {"format": "concatenated <input:u32,output:u32,instructions:u32> raw traces, little endian",
                          "file": "exp-leaf-traces.bin.gz", "raw_sha256": sha(archive), "gzip_sha256": sha(gz)}
    return results


def thresholds(trace):
    """Same grid; charge F extra instructions per unresolved (not a measured fallback)."""
    out = {}
    for arch in ("rv32im", "thumbv6m"):
        by = {v: trace["targets"][v][arch] for v in VARS}
        per = {v: {"base": x["all_domain_grid"]["mean"],
                   "continuation_probability": x["unresolved"]["n"] / x["all_domain_grid"]["n"]}
               for v, x in by.items()}
        coarse, cut = per["coarse"], per["cut"]
        at = (cut["base"] - coarse["base"]) / (
            coarse["continuation_probability"] - cut["continuation_probability"])
        out[arch] = {"mean_recipes": per, "coarse_vs_cut_equal_extra_cost_F": at,
                     "cut_dominates_reuse_on_grid_for_nonnegative_same_F":
                     cut["base"] < per["reuse"]["base"] and
                     cut["continuation_probability"] < per["reuse"]["continuation_probability"]}
    return {"meaning": "hypothetical common nonnegative cost F of continuing from an unresolved probe; "
            "no continuation measured", "per_arch": out}


def worker(args, build):
    assert sha(PARENT) == PARENT_SHA
    rows = [S-a for a in shared_lattice()[2048:]]
    assert len(rows) == 2048
    bounds = audit_bounds(rows)
    write_sources(build, rows)
    oracle = c_oracle(build, PARENT, "reference_leaf")
    ref = np.empty(N, np.uint32)
    oracle(4, START, N, ptr(ref))
    np.subtract(np.uint32(0x7f800000), ref, out=ref)
    verify_dll = build / ("native_leaf" + DLL)
    gcc(build, "-ffreestanding", "-fno-builtin", "-ftrapv", "-include", "stdint.h",
        *(build / f"{v}.c" for v in VARS), HERE / "exp_leaf_sweep.c", "-o", verify_dll)
    lib = ct.CDLL(str(verify_dll))
    bulk = lib.leaf_bulk
    bulk.argtypes, bulk.restype = [ct.c_uint32, ct.c_uint32, ct.c_uint32, PTR], None
    outs = {}
    report = {"scope": "negative exp x in (-2,-1], raw [0xbf800000,0xc0000000)",
              "native_source": "generated ISO C11 uint32_t, 0 outside, 1 unresolved, never falls back",
              "no_score_seed": True, "rg_table_bounds": bounds,
              "provenance": {"parent_sha256": PARENT_SHA, "gcc": sp.check_output(
                  [args.gcc, "--version"], text=True).splitlines()[0]},
              "anchors_le_sha256": sha(struct.pack("<2048I", *rows)),
              "ref_le_sha256": sha(ref.astype("<u4").tobytes()), "native": {}}
    extra = {START, START+1, END-1, *range(0xbfb17218-32, 0xbfb17218+33)}
    for j, variant in enumerate(VARS):
        a = np.empty_like(ref)
        bulk(j, START, N, ptr(a))
        outs[variant] = a
        miss = a == 1
        good = a > 1
        assert np.all(miss | good), "range guard triggered inside domain"
        wrong = good & (a != ref)
        assert not wrong.any(), (variant, first_where(wrong))
        ret = ct.c_uint32()
        for x in AWAY:
            bulk(j, x, 1, ct.byref(ret))
            assert ret.value == 0
        for lowout in ((ref >> 23) == 124, (ref >> 23) == 125):   # actual output word's binade
            for subset in (good & lowout, miss & lowout):
                w = first_where(subset)
                assert w is not None
                extra.add(int(w, 16))
        report["native"][variant] = {
            "c_sha256": sha(build / f"{variant}.c"), "ir_sha256": sha(build / f"{variant}.ll"),
            "input_words": N, "accepted": int(np.count_nonzero(good)),
            "unresolved": int(np.count_nonzero(miss)), "mismatch": 0,
            "unresolved_first": first_where(miss), "out_of_domain_guards_ok": len(AWAY),
            "hash_le": sha(a.astype("<u4").tobytes()),
            "partition_by_exact_output_exp": {str(e-127): {"all": int(np.count_nonzero((ref>>23) == e)),
                "accepted": int(np.count_nonzero(good & ((ref>>23) == e))),
                "unresolved": int(np.count_nonzero(miss & ((ref>>23) == e)))} for e in (124, 125)}
        }
        print(f"{variant}: {report['native'][variant]['accepted']:,} accepted, "
              f"{report['native'][variant]['unresolved']:,} unresolved", file=sys.stderr, flush=True)
    if not args.skip_exact:
        report["independent_ref"] = exact_audit(build, ref, extra)
    if not args.native_only:
        report["target_trace"] = trace_targets(build, outs, extra)
        report["cost_discriminator"] = thresholds(report["target_trace"])
    if args.emit_variant:
        out = build / f"{args.emit_variant}.c"
        (HERE / "exp-neg-probe.c").write_bytes(out.read_bytes())
        report["saved_c_probe"] = {"variant": args.emit_variant, "sha256": sha(out)}
    (HERE / args.output).write_text(json.dumps(report, indent=2) + "\n", encoding="ascii")


def main():
    import os
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--native-only", action="store_true")
    p.add_argument("--skip-exact", action="store_true")
    p.add_argument("--keep-build", action="store_true")
    p.add_argument("--emit-variant", choices=VARS)
    p.add_argument("--output", default="exp-leaf-receipt.json")
    p.add_argument("--worker", type=Path, help=argparse.SUPPRESS)
    args = p.parse_args()
    args.gcc = os.environ.get("CC", "gcc")
    if Path(args.output).name != args.output or Path(args.output).suffix != ".json":
        p.error("--output must be a JSON basename")
    if args.worker is not None:
        assert args.worker.resolve().parent == HERE
        worker(args, args.worker)
    else:
        cmd = [sys.executable, "-B", __file__, *sys.argv[1:], "--worker"]
        if args.keep_build:
            build = HERE / "exp-leaf-build"
            build.mkdir()
            sp.run([*cmd, str(build)], check=True)
        else:
            with TemporaryDirectory(prefix="exp-leaf-", dir=HERE) as name:
                sp.run([*cmd, name], check=True)


if __name__ == "__main__":
    main()
