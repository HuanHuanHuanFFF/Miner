"""Test a one-MUL, one-lookup modulo lift with unrestricted table words.

Grammar (uint32 operations):
    p = w*a;  index = (p >> k) & ((1<<b)-1)
    y = base + ((p + table[index]) >> q)

The fit counts optimum matches even if the matching subset were known for
free. This neither uses an official seed nor counts CPU instructions.
"""

import argparse
import ctypes
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

import numpy as np


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
PARENT = HERE.parents[1]/"r03-90m/analysis/public-champion-50.c"
HEADER = ROOT/".runtime/eik-r01/eik.h"
PARENT_SHA = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
HEADER_SHA = "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
WRAP = 1 << 32


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def oracle_count(ix, r, q):
    """Max circular sliding overlap of equal-width bias intervals per bucket."""
    order = np.lexsort((r, ix))
    r = r[order]
    labels = ix[order]
    breaks = np.r_[0, 1+np.flatnonzero(labels[:-1] != labels[1:]), len(labels)]
    best = 0
    for a, b in zip(breaks[:-1], breaks[1:], strict=True):
        part = r[a:b]
        v = np.r_[part, part + WRAP]
        # Interval i permits b in [r_i,r_i+2**q-1] modulo 2**32.
        # An optimum overlap can start at one of the lower endpoints.
        span = np.searchsorted(v, part+(1 << q)-1, side="right") - np.arange(b-a)
        best += int(span.max())
    return best


def words(sign, nbits):
    count = 1 << nbits
    stride = 1 << (23-nbits)
    i = np.arange(count, dtype=np.uint32)
    j = (i * np.uint32(0x12bd79e3) + np.uint32(0x381c03f5)) & (stride-1)
    return (i*stride+j) | np.uint32(0x3f800000 | sign << 31)


def measure(lib, fn, sign, nbits):
    ws = words(sign, nbits)
    ys = np.empty_like(ws)
    code = ("exp", "sigmoid", "tanh").index(fn)
    lib.batch(code, ws.ctypes.data, ys.ctypes.data, len(ws))
    w, y = ws.astype(np.int64), ys.astype(np.int64)
    base = int(y.min())
    dy = int(y[-1]-y[0])
    dx = int(w[-1]-w[0])
    record = {}
    shape_count = 0
    for q in (0, 4, 7, 9):
        if (int(y.max())-base) << q >= WRAP:
            continue
        natural = (dy << q)/dx
        choices = {round(natural*n/16) % WRAP for n in (8, 12, 15, 16, 17, 20, 24)}
        choices |= {0x9e3779b9, 0x1e35a7bd, 0x5985dc29}
        for a in sorted(choices):
            # Unsigned multiplication truncates deliberately; int64 could
            # overflow for a*x, so multiply u32 and widen afterwards.
            prod = (ws * np.uint32(a)).astype(np.int64)
            err = (((y - base) << q) - prod) & (WRAP-1)
            for b in (6, 8, 10):
                for k in sorted({0, 8, 16, 32-b}):
                    ix = (prod >> k) & ((1 << b)-1)
                    n = oracle_count(ix, err, q)
                    shape_count += 1
                    if b not in record or n > record[b]["matched"]:
                        record[b] = {
                            "count": len(ws), "matched": n,
                            "fraction": n / len(ws), "multiplier": f"{a:08x}",
                            "output_phase_bits": q, "index_shift": k,
                            "table_bytes": 4*(1 << b), "offset_hex": f"{base:08x}",
                        }
    return {"function": fn, "negative": bool(sign), "templates_tested": shape_count,
            "by_index_bits": record}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("result", type=Path)
    p.add_argument("--bits", type=int, default=13)
    args = p.parse_args()
    assert 10 <= args.bits <= 16 and sha(PARENT) == PARENT_SHA and sha(HEADER) == HEADER_SHA
    with tempfile.TemporaryDirectory(prefix="eik-r05-hash-", dir=ROOT/".runtime") as td:
        out = Path(td)/("hash.dll" if os.name == "nt" else "libhash.so")
        cc = os.environ.get("CC", "gcc")
        subprocess.run([cc, "-O2", "-std=c11", "-shared", "-DEIK_SEL=0",
                        "-include", str(HEADER), str(PARENT),
                        str(HERE.parent/"shift-screen/batch.c"), "-o", str(out)], check=True)
        lib = ctypes.CDLL(str(out))
        try:
            lib.batch.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint32]
            lib.batch.restype = None
            reports = [measure(lib, fn, sign, args.bits) for fn, sign in
                       (("exp", 0), ("exp", 1), ("sigmoid", 0), ("sigmoid", 1), ("tanh", 0))]
        finally:
            if os.name == "nt":
                import _ctypes
                _ctypes.FreeLibrary(lib._handle)
    metadata = {"scope": "deterministic, unscored bit grid on central binades; table-match oracle only",
                "reference_sha256": PARENT_SHA, "rows": reports, "seed": None}
    text = json.dumps(metadata, indent=2)+"\n"
    args.result.write_text(text, encoding="ascii", newline="\n")
    print(text, end="")


if __name__ == "__main__":
    main()
