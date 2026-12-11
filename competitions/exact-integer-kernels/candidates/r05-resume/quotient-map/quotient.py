"""Seed-free midpoint error automaton for [1,2). Writes only below this file.

    python -B quotient.py                         # five rank maps + exhaustive C test
    python -B quotient.py --one --keep-build       # minimal C prototype alone
    python -B quotient.py --trace                  # also LLVM ELF + ISA trace
    python -B quotient.py --one --trace --archive-traces  # raw traces as .bin.gz

No score inputs are read. The independent exact-c oracle is optional for
reproduction where the pinned local template is absent (--skip-exact).
"""

import argparse
import ctypes as ct
import gzip
import hashlib
import json
import os
from pathlib import Path
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

import numpy as np


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
PARENT = HERE.parents[1] / "r03-90m" / "analysis" / "public-champion-50.c"
TEMPLATE = ROOT / ".runtime" / "eik-r01" / "template.c"
HEADER = ROOT / ".runtime" / "eik-r01" / "eik.h"
PARENT_SHA = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
TEMPLATE_SHA = "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"
HEADER_SHA = "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
WORD = 0x3F800000
N = 1 << 23
TERM = 1 << 31
SS = ("sigmoid+", "sigmoid-", "tanh|x|", "exp+", "exp-")
PTR = ct.POINTER(ct.c_uint32)
DLL = ".dll" if os.name == "nt" else ".so"


def sha(path_or_bytes):
    return hashlib.sha256(path_or_bytes.read_bytes()
                          if isinstance(path_or_bytes, Path) else path_or_bytes).hexdigest()


def ptr(a):
    return a.ctypes.data_as(PTR)


def gcc(build, *args):
    opt = os.environ.get("CC", "gcc")
    sp.run([opt, "-std=c11", "-O2", "-shared",
            *(["-static-libgcc"] if os.name == "nt" else ["-fPIC"]), *map(str, args)],
           check=True, cwd=build,
           env={**os.environ, **dict.fromkeys(("TMP", "TEMP", "TMPDIR"), str(build))})


def get_oracle(lib):
    read = lib.read_ranks
    read.argtypes = [ct.c_uint32] * 3 + [PTR]
    read.restype = None
    return read


def floors(y, k, a, d):
    """Exact interval of possible endpoint-chord biases, one closed interval per row."""
    n = 1 << k
    count = len(a)
    lo, hi = np.empty(count, np.int64), np.empty(count, np.int64)
    # Chunk offsets as well as rows; no full-binade temporary matrix required.
    offset_block = min(n, 1 << 17)
    row_block = max(1, (1 << 18) // offset_block)
    y = y[:-1].reshape(count, n)
    for t in range(0, count, row_block):
        sl = slice(t, t + row_block)
        low, high = np.zeros(len(a[sl]), np.int64), np.full(len(a[sl]), n - 1, np.int64)
        for i in range(0, n, offset_block):
            xx = np.arange(i, i + offset_block, dtype=np.int64)
            r = n * (y[sl, i:i + offset_block].astype(np.int64) - a[sl, None]) - d[sl, None] * xx
            low = np.maximum(low, r.max(axis=1))
            high = np.minimum(high, r.min(axis=1) + n - 1)
        lo[sl], hi[sl] = low, high
    return lo, hi


def collisions(k, a, d, e, lo, hi):
    """Necessary-key counterexamples. All selected groups are <=2^16 prefixes."""
    result = {}
    for p, q in ((0, 0), (6, 6), (8, 8)):
        a_mask, j_mask = (1 << p) - 1, (1 << q) - 1
        varying, disjoint = None, None
        e_old, b_old = {}, {}
        clashes_e, clashes_b = set(), set()

        def witness(i):
            return {"start": f"0x{WORD+(i << k):08x}", "A": int(a[i]), "D": int(d[i]),
                    "E": int(e[i]), "allowed_bias": [int(lo[i]), int(hi[i])]}

        for i, (ac, dc, ec, lc, hc) in enumerate(zip(a, d, e, lo, hi, strict=True)):
            key = (int(dc), int(ac) & a_mask, i & j_mask)
            j = e_old.setdefault(key, i)
            if ec != e[j]:
                clashes_e.add(key)
                if varying is None:
                    varying = [witness(j), witness(i)]
            if lc <= hc:
                jlo, jhi = b_old.setdefault(key, (i, i))
                if lc > hi[jhi] or hc < lo[jlo]:
                    clashes_b.add(key)
                    if disjoint is None:
                        disjoint = [witness(jhi if lc > hi[jhi] else jlo), witness(i)]
                b_old[key] = (i if lc > lo[jlo] else jlo, i if hc < hi[jhi] else jhi)
        result[f"{p}/{q}"] = {"all_keys": len(e_old), "varying_E_keys": len(clashes_e),
                               "varying_E_first": varying, "chord_feasible_keys": len(b_old),
                               "disjoint_bias_keys": len(clashes_b), "disjoint_bias_first": disjoint}
    return result


class Graph:
    def __init__(self):
        self.map = {}
        self.rows = []

    def intern(self, row):
        i = self.map.get(row)
        if i is None:
            i = len(self.rows)
            assert i < TERM
            self.rows.append(row)
            self.map[row] = i
        return i

    def reachable(self, roots):
        todo = list(roots)
        keep = set()
        while todo:
            s = todo.pop()
            if s >= TERM or s in keep:
                continue
            keep.add(s)
            _, left, right = self.rows[s]
            todo.extend((left, right))
        return keep

    def compact(self, keep, root):
        # Preserve deterministic bottom-up order; terminal tags are not indices.
        ids = {s: i for i, s in enumerate(sorted(keep))}
        new = Graph()
        for s in sorted(keep):
            e, left, right = self.rows[s]
            new.intern((e, ids.get(left, left), ids.get(right, right)))
        assert len(new.rows) == len(keep)
        return new, ids.get(root, root)


def build_graph(y, graph, free_graph, probe):
    """Return exact graph and the free-terminal-phase relaxation, layer by layer."""
    states = np.full(N, TERM, dtype=np.uint32)
    free_states = states
    rows = []
    for k in range(1, 24):
        n = 1 << k
        ab = y[::n].astype(np.int64)
        a, d = ab[:-1], np.diff(ab)
        e = y[n//2::n].astype(np.int64) - (a + (d >> 1))
        lo, hi = floors(y, k, a, d)
        term = lo <= hi
        assert np.all((e[term] == 0) | (e[term] == 1))
        assert np.all(lo[term] < n) and np.all(lo[term] >= 0)
        packed = np.full(len(term), TERM, dtype=np.uint32)
        packed[term] |= lo[term].astype(np.uint32)
        free = np.full(len(term), TERM, dtype=np.uint32)
        good_product = d[term] * (n - 1) + lo[term]

        def fill(children, result, interner):
            triples = np.column_stack((e[~term], children[::2][~term], children[1::2][~term]))
            unique, inv = np.unique(triples, axis=0, return_inverse=True)
            ids = np.fromiter((interner.intern(tuple(map(int, r))) for r in unique), np.uint32)
            result[~term] = ids[inv.reshape(-1)]
            return len(unique), int(np.abs(unique[:, 0]).max(initial=0))

        uniq, max_e = fill(states, packed, graph)
        uniq_free, _ = fill(free_states, free, free_graph)
        rows.append({
            "k": k, "intervals": len(term), "chord_feasible": int(np.count_nonzero(term)),
            "distinct_terminal_phases": int(len(np.unique(lo[term]))),
            "max_terminal_product_plus_bias": int(good_product.max(initial=0)),
            "distinct_states": uniq, "distinct_states_free_terminal_phase": uniq_free,
            "max_abs_nonterminal_E": max_e,
        })
        if probe and k in (7, 9, 11, 13):
            rows[-1]["implicit_key_test"] = collisions(k, a, d, e, lo, hi)
        states, free_states = packed, free
    assert len(states) == 1 and len(free_states) == 1
    return {"input_words_excluding_end": N, "rank_A": int(y[0]), "rank_B": int(y[-1]),
            "root": int(states[0]), "root_free_terminal_phase": int(free_states[0]),
            "layers": rows}


def emit_c(build, report, graph):
    """Store one (unsigned error, left reference, right reference) per state."""
    a, b, root = (report[key] for key in ("rank_A", "rank_B", "root"))
    top = max(row["max_terminal_product_plus_bias"] for row in report["layers"])
    assert top < (1 << 32), "32-bit terminal multiplication would wrap"
    assert root < TERM
    c = build / "kernel.c"
    with c.open("w", encoding="ascii", newline="\n") as f:
        f.write("/* Generated one-class experiment. No fallback. */\n")
        f.write("static const uint32_t rows[][3] = {\n")
        for e, l, r in graph.rows:
            f.write(f"    {{0x{e&0xffffffff:08x}u, 0x{l:08x}u, 0x{r:08x}u}},\n")
        f.write(f"""}};

uint32_t quotient_sigmoid(uint32_t x)
{{
    if ((x >> 23) != 127u) return 0xffffffffu;
    uint32_t a = {a}u, b = {b}u, s = {root}u, k = 23u;
    while (s < 0x80000000u) {{
        uint32_t m = a + ((b - a) >> 1) + rows[s][0];
        --k;
        if ((x >> k) & 1u) {{
            a = m;
            s = rows[s][2];
        }} else {{
            b = m;
            s = rows[s][1];
        }}
    }}
    uint32_t u = x & ((1u << k) - 1u);
    return a + (((b - a) * u + (s & 0x7fffffffu)) >> k);
}}
""")
    return c


def exact_audit(build, y, source, header, witnesses):
    assert sha(source) == TEMPLATE_SHA and sha(header) == HEADER_SHA
    lib = build / ("exact" + DLL)
    gcc(build, "-ffreestanding", "-fno-builtin", "-include", header,
        source, HERE / "sweep.c", "-o", lib)
    exact_lib = ct.CDLL(str(lib))
    exact = get_oracle(exact_lib)
    # Fixed subdivision plus endpoints and one-step neighbors around it;
    # determine these by the representation domain, not by discrepancies.
    grid = sorted({min(N, max(0, i + d)) for i in range(0, N + 1, 1024)
                   for d in (-1, 0, 1)})
    val = ct.c_uint32()
    for i in sorted(set(grid) | witnesses):
        exact(0, WORD + i, 1, ct.byref(val))
        assert val.value == int(y[i]), (hex(WORD + i), hex(val.value), hex(int(y[i])))
    return {"sha256": TEMPLATE_SHA, "grid_base_spacing": 1024,
            "grid_with_neighbors": len(grid), "witness_interval_words": len(witnesses),
            "combined_checked_words": len(set(grid) | witnesses), "mismatch": 0}


def worker(args, build):
    assert sha(PARENT) == PARENT_SHA
    oracle_path = build / ("oracle" + DLL)
    gcc(build, "-DEIK_SEL=1", "-include", "stdint.h", PARENT, HERE / "sweep.c", "-o", oracle_path)
    read = get_oracle(ct.CDLL(str(oracle_path)))
    graph, free_graph = Graph(), Graph()
    report = {"purpose": "development-only exact rank-class representation; not official scoring",
              "raw_word_scope": "0x3f800000..0x3fffffff (extra right endpoint 0x40000000)",
              "oracle_sha256": PARENT_SHA, "EIK_SEL": 1, "seed": None,
              "gcc": sp.check_output([os.environ.get("CC", "gcc"), "--version"], text=True).splitlines()[0],
              "numpy": np.__version__, "layers_by_map": {}, "prefix_pool": []}
    y = np.empty(N + 1, dtype=np.uint32)
    roots, free_roots = [], []
    for j, name in enumerate(SS[:1] if args.one else SS):
        start = WORD | (0x80000000 if j in (1, 4) else 0)
        read(j, start, N + 1, ptr(y))
        assert np.all(y[1:] >= y[:-1])
        one = build_graph(y, graph, free_graph, j == 0)
        one["ranks_sha256_little_endian"] = sha(y.astype("<u4").tobytes())
        report["layers_by_map"][name] = one
        roots.append(one["root"])
        free_roots.append(one["root_free_terminal_phase"])
        keep = graph.reachable(roots)
        keep_free = free_graph.reachable(free_roots)
        report["prefix_pool"].append({
            "through_map": name, "reachable_states": len(keep),
            "bytes_at_12_per_reachable_state": 12 * len(keep),
            "reachable_states_free_terminal_phase": len(keep_free),
            "interned_including_orphans": len(graph.rows),
            "interned_including_orphans_free_terminal_phase": len(free_graph.rows),
        })
        print(f"{name}: cumulative {len(keep):,} reachable states "
              f"({len(keep_free):,} with free phases)", file=sys.stderr, flush=True)
        if j == 0:
            live_graph, live_root = graph.compact(keep, one["root"])
            model = {**one, "root": live_root}
            source = emit_c(build, model, live_graph)
            verify_dll = build / ("verify" + DLL)
            gcc(build, "-ftrapv", "-DCHECK_KERNEL", "-include", "stdint.h",
                source, PARENT, "-DEIK_SEL=1", HERE / "sweep.c", "-o", verify_dll)
            lib = ct.CDLL(str(verify_dll))
            check = lib.verify_kernel
            check.argtypes, check.restype = [ct.c_uint32, ct.c_uint32, PTR], ct.c_uint32
            i = check(WORD, N, ptr(y))
            assert i == N, f"C disagreement at 0x{WORD+i:08x}"
            call = lib.quotient_sigmoid
            call.argtypes, call.restype = [ct.c_uint32], ct.c_uint32
            misses = [0, 0x80000000, WORD - 1, WORD + N, WORD | 0x80000000, 0x7f800001, 0xffffffff]
            assert all(call(x) == 0xffffffff for x in misses)
            report["native"] = {"all_words": N, "oracle_disagree": 0,
                                "out_of_scope_checks": len(misses), "c_sha256": sha(source)}
            if not args.skip_exact:
                w = one["layers"][6]["implicit_key_test"]["8/8"]  # k=7
                starts = [int(x["start"], 16)-WORD for kind in ("varying_E_first", "disjoint_bias_first")
                          for x in (w[kind] or [])]
                assert len(starts) == 4
                audit = {i for start in starts for i in range(start, start+129)}
                report["native"]["independent_exact_c"] = exact_audit(
                    build, y, args.template, args.header, audit)
            if args.trace:
                from trace import run_targets
                report["trace"] = run_targets(build, model, live_graph.rows, y)
                if args.archive_traces:
                    for name, target in report["trace"]["targets"].items():
                        raw = (build / f"{name}-trace.bin").read_bytes()
                        assert sha(raw) == target["trace_sha256"]
                        gz = gzip.compress(raw, mtime=0)
                        filename = f"{name}-trace.bin.gz"
                        (HERE / filename).write_bytes(gz)
                        target["trace_archive"] = {"file": filename, "gzip_sha256": sha(gz)}
    (HERE / args.output).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--one", action="store_true")
    p.add_argument("--trace", action="store_true")
    p.add_argument("--archive-traces", action="store_true")
    p.add_argument("--skip-exact", action="store_true")
    p.add_argument("--template", type=Path, default=TEMPLATE)
    p.add_argument("--header", type=Path, default=HEADER)
    p.add_argument("--output", default="receipt.json")
    p.add_argument("--keep-build", action="store_true")
    p.add_argument("--worker", type=Path, help=argparse.SUPPRESS)
    args = p.parse_args()
    if args.archive_traces and not args.trace:
        p.error("--archive-traces requires --trace")
    if Path(args.output).name != args.output or Path(args.output).suffix != ".json":
        p.error("--output must be a JSON basename")
    args.template, args.header = args.template.resolve(), args.header.resolve()
    if args.worker is not None:
        assert args.worker.resolve().parent == HERE
        worker(args, args.worker)
    else:
        cmd = [sys.executable, "-B", __file__, *sys.argv[1:], "--worker"]
        if args.keep_build:
            build = HERE / "build"
            build.mkdir(exist_ok=False)
            sp.run([*cmd, str(build)], check=True)
        else:
            # Windows cannot unlink a DLL opened by the current process.
            with TemporaryDirectory(prefix="build-", dir=HERE) as build:
                sp.run([*cmd, build], check=True)


if __name__ == "__main__":
    main()
