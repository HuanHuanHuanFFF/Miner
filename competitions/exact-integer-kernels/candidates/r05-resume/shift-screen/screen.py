"""Explore one-shift and two-shift residual kernels without benchmark inputs.

For each fixed high-bit tile, grant an oracle coefficient and one arbitrary
base constant. Count the largest number of exact outputs a tile could
serve. This is a ceiling on this grammar *on the sampled grid*, not a
proof about untested words or a scored kernel. Membership is given free.
"""

import argparse
import ctypes
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile

import numpy as np


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
PARENT = HERE.parents[1] / "r03-90m/analysis/public-champion-50.c"
HEADER = ROOT / ".runtime/eik-r01/eik.h"
PARENT_SHA = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
HEADER_SHA = "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
FUNCS = ("exp", "sigmoid", "tanh")
EXPONENTS = range(-4, 4)
N = 64


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def typical_mass(fn, sign, exponent):
    def abs_mass(sd):
        a = math.ldexp(1.0, exponent) / (sd * math.sqrt(2))
        return math.erfc(a) - math.erfc(2 * a)
    if fn == "exp":
        return (0.9 if sign else 0.1) * abs_mass(3)
    return 0.5 * (0.8 * abs_mass(3) + 0.2 * abs_mass(1))


def terms_for(t):
    single = [np.zeros_like(t)]
    single += [t >> q for q in range(20)]
    single += [t << q for q in range(1, 6)]
    two = {(a, b) for a in range(-11, 5) for b in range(a + 1, min(a + 9, 6))}
    shift = lambda u, q: u << q if q >= 0 else u >> -q
    return (
        np.stack(single, axis=0),
        np.stack([shift(t, a) + sign * shift(t, b)
                  for a, b in sorted(two) for sign in (-1, 1)], axis=0),
    )


def tile_winners(answer, pattern, polarity):
    # Output modulo 2^32. Bias may vary by tile and by chosen pattern.
    q = np.sort((answer[None, :, :] - polarity * pattern) & 0xffffffff, axis=2)
    i = np.arange(q.shape[2], dtype=np.int64)[None, None, :]
    change = np.empty_like(q, dtype=np.bool_)
    change[:, :, 0] = True
    change[:, :, 1:] = q[:, :, 1:] != q[:, :, :-1]
    length = 1 + i - np.maximum.accumulate(np.where(change, i, 0), axis=-1)
    return length.max(axis=(0, 2))


def corpus(bits):
    tile_width = 1 << (23 - bits)
    n = np.arange(N, dtype=np.int64)[None, :]
    i = np.arange(1 << bits, dtype=np.int64)[:, None]
    stride = tile_width // N
    residual = n * stride + ((0x1e35a7bd * (n + 1) + 0x2593 * i) & (stride - 1))
    return (i * tile_width + residual).astype(np.uint32), residual


def native_counts(dll, bits):
    offsets, t = corpus(bits)
    small, medium = terms_for(t)
    report = []
    for fn in FUNCS:
        for sign in (0, 1):
            for e in EXPONENTS:
                words = offsets | np.uint32((sign << 31) | ((e + 127) << 23))
                output = np.empty_like(words)
                call = dll.batch
                call.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint32]
                call(("exp", "sigmoid", "tanh").index(fn), words.ctypes.data,
                     output.ctypes.data, output.size)
                polarity = -1 if sign and fn != "tanh" else 1
                # Use bounded tile batches to keep the local memory footprint low.
                best_s, best_m = [], []
                for start in range(0, len(t), 24):
                    end = min(len(t), start + 24)
                    y = output[start:end].astype(np.int64)
                    p = tile_winners(y, small[:, start:end, :], polarity)
                    q = tile_winners(y, medium[:, start:end, :], polarity)
                    best_s.extend(p.tolist())
                    best_m.extend(np.maximum(p, q).tolist())
                report.append({
                    "fn": fn, "negative": bool(sign), "input_exp": e,
                    "nominal_typical_mass": typical_mass(fn, sign, e),
                    "grid_count": int(output.size),
                    "oracle_one_shift": sum(best_s) / output.size,
                    "oracle_two_shifts": sum(best_m) / output.size,
                })
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("out", type=Path)
    ap.add_argument("--index-bits", type=int, nargs="+", default=[6, 8])
    args = ap.parse_args()
    assert all(1 <= b <= 9 for b in args.index_bits)
    assert sha(PARENT) == PARENT_SHA and sha(HEADER) == HEADER_SHA
    with tempfile.TemporaryDirectory(prefix="eik-r05-shift-", dir=ROOT / ".runtime") as td:
        library = Path(td) / ("batch.dll" if os.name == "nt" else "libbatch.so")
        subprocess.run([
            "gcc", "-std=c11", "-O2", "-shared", "-DEIK_SEL=0",
            "-include", str(HEADER), str(PARENT), str(HERE / "batch.c"), "-o", str(library),
        ], check=True)
        dll = ctypes.CDLL(str(library))
        try:
            results = {b: native_counts(dll, b) for b in args.index_bits}
        finally:
            if os.name == "nt":
                import _ctypes
                _ctypes.FreeLibrary(dll._handle)
    data = {
        "scope": "optimistic per-tile template and membership oracle on an independent grid, not target scoring",
        "reference_sha256": PARENT_SHA, "header_sha256": HEADER_SHA,
        "samples_per_tile": N, "index_bits": args.index_bits, "all_rows": results,
    }
    for b, rows in results.items():
        for fn in FUNCS:
            rr = [r for r in rows if r["fn"] == fn]
            covered = sum(r["nominal_typical_mass"] for r in rr)
            one = sum(r["nominal_typical_mass"] * r["oracle_one_shift"] for r in rr) / covered
            two = sum(r["nominal_typical_mass"] * r["oracle_two_shifts"] for r in rr) / covered
            print(f"{b}-bit {fn}: grid oracle fraction on this range {one:.4f} / {two:.4f}, "
                  f"typical range mass {covered:.4%}")
    args.out.write_text(json.dumps(data, indent=2) + "\n", encoding="ascii", newline="\n")


if __name__ == "__main__":
    main()
