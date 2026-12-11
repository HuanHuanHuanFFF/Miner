"""GCC UB-trapped exact-c comparison and paired companion ISA replay."""

from collections import Counter
from contextlib import contextmanager
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic
from zipfile import ZipFile

import llvmlite.binding as llvm

from companion import make_digit, make_square
from design import HERE, M, W, BEGIN, digest, digit_model, emit, save, square_model

# Reuse the prior *read-only* archive and replay scripts. Build only here.
sys.path.insert(0, str(HERE.parent / "curvature-atlas/entry-probe"))
from check import ARC_HASH, BASE_HASH, BOUNDARY, CC, FLAGS, R05, REF_HASH, controls, fixed_files, grid_hash
from target import TRACER_HASH, tracer

PORTFOLIO = R05 / "measurement/artifact-48755072668.zip"
PORTFOLIO_HASH = "23fca8599904704734047723a341e658d65b3854d9b1a923ad7e14457e43c1df"


def portfolio():
    assert digest(PORTFOLIO.read_bytes()) == PORTFOLIO_HASH
    with ZipFile(PORTFOLIO) as z:
        r = z.read("r05-public-portfolio.jsonl.gz")
        assert digest(z.read("former-50.c")) == BASE_HASH
    out = {}
    for line in gzip.decompress(r).splitlines():
        isa, fn, w, y, ns = json.loads(line)
        if fn == "exp":
            w = int(w, 16)
            o = out.setdefault(isa, {})
            assert w not in o
            o[w] = (int(y, 16), ns["50"], "portfolio")
    assert list(out) == ["rv32im", "thumbv6m"]
    assert len(out["rv32im"]) == 6728 and out["rv32im"].keys() == out["thumbv6m"].keys()
    return out, digest(r)


def grid(ds, stride):
    out = set(BOUNDARY)
    for s in (0, 1 << 31):
        for e in range(-3, 3):
            w = s | ((e + 127) << 23)
            out.update(range(w, w + M, stride))
            out.update((w - 1, w, w + M - 1, w + M))
            for c in ds[0][1:12]:
                f = (c >> (e + 6)) - M
                for z in range(f - 2, f + 3):
                    if 0 <= z < M:
                        out.add(w + z)
    for w in range(BEGIN, BEGIN + M + 1, W):
        out.update((w - 1, w, w + 1))
    return out


HOST_C = """
uint32_t sq_probe(uint32_t);
uint32_t digit_probe(uint32_t);
uint32_t sq_entry(uint32_t);
uint32_t digit_entry(uint32_t);
uint32_t check_words(uint32_t n, const uint32_t *words, uint32_t hit[2]) {
    for (uint32_t i = 0u; i < n; ++i) {
        uint32_t w = words[i], r = eik_exp(w);
        uint32_t q = sq_probe(w), d = digit_probe(w);
        hit[0] += (q != 0u);
        hit[1] += (d != 0u);
        if ((q && q != r) || (d && d != r) || sq_entry(w) != r || digit_entry(w) != r)
            return i+1u;
    }
    return 0u;
}
"""


@contextmanager
def cc(source):
    h, ref = fixed_files()
    with TemporaryDirectory(prefix="host-build-", dir=HERE) as tmp:
        d = Path(tmp)
        c, t = d / "generated.c", d / "check.c"
        c.write_bytes(source)
        t.write_bytes(HOST_C.encode("ascii"))
        lib = d / ("check.dll" if os.name == "nt" else "check.so")
        env = dict(os.environ, TMP=tmp, TEMP=tmp, TMPDIR=tmp)
        subprocess.run([CC, *FLAGS, "-shared", "-static-libgcc", "-include", str(h),
                        str(c), str(t), str(ref), "-o", str(lib)],
                       cwd=d, env=env, check=True, timeout=30)
        hdl = ct.CDLL(str(lib))
        for name in ("sq_probe", "digit_probe", "sq_entry", "digit_entry", "eik_exp"):
            fn = getattr(hdl, name)
            fn.argtypes = [ct.c_uint32]
            fn.restype = ct.c_uint32
        fn = hdl.check_words
        fn.argtypes = [ct.c_uint32, ct.POINTER(ct.c_uint32), ct.POINTER(ct.c_uint32)]
        fn.restype = ct.c_uint32
        try:
            yield hdl
        finally:
            if os.name == "nt":
                from _ctypes import FreeLibrary
                FreeLibrary(hdl._handle)


def mean(v):
    return sum(v) / len(v) if v else None


def compare(calls, archived, in_scope):
    tr = {w: (r, n) for w, r, _, _, n in calls}
    pairs = [(w, *tr[w], row[1]) for w, row in archived.items() if tr[w][0] != "scope" or not in_scope]
    hit = [p for p in pairs if p[1] == "hit"]
    old = sum(x[-1] for x in pairs)
    save_ins = sum(max(0, o-n) for w, r, n, o in hit)
    return {
        "paired_n": len(pairs), "paired_hits": len(hit),
        "hit_new_mean": mean([x[2] for x in hit]), "hit_50_mean": mean([x[3] for x in hit]),
        "hit_strictly_faster": sum(n < o for _, _, n, o in hit),
        "hit_strictly_faster_first_word": next((f"{w:08x}" for w, _, n, o in hit if n < o), None),
        "all_50_mean": old / len(pairs),
        "probe_plus_archived_50_on_miss_mean": mean([n + (o if r != "hit" else 0) for _, r, n, o in pairs]),
        "free_oracle_saved_instructions": save_ins, "free_oracle_saved_fraction": save_ins / old,
    }


def main():
    t0 = monotonic()
    src, squares, digits, design = emit()
    assert src == (HERE / "generated.c").read_bytes()
    hot, hhash = controls()
    port, phash = portfolio()
    must = set(hot["rv32im"]) | set(port["rv32im"])
    words = sorted(grid(digits, 257) | must)
    traceset = sorted(grid(digits, 8191) | must)
    errors = (ct.c_uint32 * 2)()
    forms = (("sq", square_model, squares, make_square(squares)),
             ("digit", digit_model, digits, make_digit(digits)))
    with cc(src) as lib:
        bad = lib.check_words(len(words), (ct.c_uint32 * len(words))(*words), errors)
        assert not bad, f"{words[bad-1]:08x}"
        oracle = {w: lib.eik_exp(w) for w in traceset}
        cases = {}
        for name, f, values, _ in forms:
            m = cases[name] = {}
            fn = getattr(lib, f"{name}_probe")
            for w in traceset:
                y, r = f(w, values)
                assert fn(w) == y, (name, f"{w:08x}", y)
                assert (not y) or y == oracle[w]
                m[w] = (y, r)
    save(HERE / "host.json", {
        "scope": "real unsigned C11, UB trap, fixed exact-c compared and invoked on misses; unscored grids",
        "source_sha256": design["source_sha256"], "exact_c_sha256": REF_HASH,
        "harness_sha256": digest(HOST_C.encode("ascii")),
        "compiler": subprocess.check_output([CC, "--version"], text=True).splitlines()[0], "flags": FLAGS,
        "grid_words": len(words), "grid_little_endian_u32_sha256": grid_hash(words),
        "grid_policy": "stride 257 both signs each input binade, square and output-ln2 boundaries, specials, both archived development grids",
        "paths": {name: {"accepted": errors[i], "actual_fallback": len(words) - errors[i], "mismatches": 0}
                  for i, (name, *_other) in enumerate(forms)},
        "seconds": round(monotonic() - t0, 3),
    })
    t, thumb_h = tracer()
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    results, raw = {}, []
    for name, _, _, ir in forms:
        targets = {}
        for isa, triple, cpu, feat, replay in (
            ("rv32im", "riscv32-unknown-none-elf", "generic-rv32", "+m,-c", t.rv32),
            ("thumbv6m", "thumbv6m-none-eabi", "cortex-m0plus", "", t.thumb),
        ):
            tm = llvm.Target.from_triple(triple).create_target_machine(
                cpu=cpu, features=feat, opt=2, reloc="static", codemodel="small")
            mod = llvm.parse_assembly(ir)
            mod.triple, mod.data_layout = triple, str(tm.target_data)
            mod.verify()
            pb = llvm.create_pass_builder(tm, llvm.create_pipeline_tuning_options(speed_level=2))
            pb.getModulePassManager().run(mod, pb)
            mod.verify()
            obj, asm = tm.emit_object(mod), tm.emit_assembly(mod).encode("ascii")
            start, mem, sections, relocs = t.image(obj, "entry")
            calls, routes = [], {}
            for w, (y, route) in cases[name].items():
                got, n = replay(start, mem, w)
                assert got == (w if not y else y), (name, isa, hex(w), hex(got), route)
                for archive in (hot[isa], port[isa]):
                    assert w not in archive or archive[w][0] == oracle[w]
                calls.append((w, route, got, oracle[w], n))
                routes.setdefault(route, []).append((w, got, n))
                raw.append([name, isa, f"{w:08x}", route, f"{got:08x}", f"{oracle[w]:08x}", n,
                            hot[isa][w][1] if w in hot[isa] else None,
                            port[isa][w][1] if w in port[isa] else None])
            (HERE / f"{name}-{isa}.s").write_bytes(asm)
            targets[isa] = {
                "elf_sha256": digest(obj), "assembly_sha256": digest(asm), "sections": sections,
                "code_tables_bytes": sum(sections.values()), "relocations": relocs,
                "retired": {r: t.aggregate(q) for r, q in routes.items()},
                "archived_hot_scope": compare(calls, hot[isa], True),
                "archived_portfolio_scope": compare(calls, port[isa], True),
                "archived_portfolio_all": compare(calls, port[isa], False),
            }
        results[name] = {"companion_ir_sha256": digest(ir.encode("ascii")), "targets": targets}
    data = gzip.compress(("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in raw)).encode("ascii"),
                         mtime=0)
    (HERE / "target.jsonl.gz").write_bytes(data)
    report = {
        "scope": "RV32IM/M0+ companion ELF retirement from raw input to output or ABI-ready handoff marker; not fixed Clang C or official evaluation",
        "fallback": "GCC path actually calls fixed exact-c on a miss; ELF returns restored input marker; hypothetical splice adds same-word archived #50 and no extra link/transfer",
        "llvm": llvm.llvm_version_info, "opt": "O2 module and O2 target backend",
        "generated_c_sha256": design["source_sha256"], "archived_50_c_sha256": BASE_HASH,
        "trace_original_py_sha256": TRACER_HASH, "thumb_replay_extended_sha256": thumb_h,
        "archive_hot_zip_sha256": ARC_HASH, "archive_hot_trace_sha256": hhash,
        "archive_portfolio_zip_sha256": PORTFOLIO_HASH, "archive_portfolio_trace_sha256": phash,
        "trace_grid_n": len(traceset), "trace_grid_little_endian_u32_sha256": grid_hash(traceset),
        "trace_policy": "stride 8191 central signs and binades; same boundaries & archived words as host",
        "target_raw_fields": ["shape", "isa", "input_hex", "route", "elf_word_or_marker_hex", "exact_hex",
                              "probe_retired", "hot_50_or_null", "portfolio_50_or_null"],
        "trace_gzip_sha256": digest(data), "target_paths": results,
        "seconds_host_and_target": round(monotonic() - t0, 3),
    }
    save(HERE / "target.json", report)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
