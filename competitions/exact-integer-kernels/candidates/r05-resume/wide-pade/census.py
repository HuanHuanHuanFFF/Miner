"""Integer-interval probe for the shared exp-deficit coordinate near zero."""

import argparse
import ctypes
from fractions import Fraction as F
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
PARENT = HERE.parents[1] / "r03-90m/analysis/public-champion-50.c"
HEADER = ROOT / ".runtime/eik-r01/eik.h"
PARENT_SHA = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
HEADER_SHA = "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
FUNC = ("exp", "sigmoid", "tanh")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rne(value):
    if not value:
        return 0
    n, d = value.numerator, value.denominator
    assert n > 0 and d > 0
    e = n.bit_length() - d.bit_length()
    if (n < d << e if e >= 0 else n << -e < d):
        e -= 1
    shift = max(e-23, -149)
    if shift >= 0:
        d <<= shift
    else:
        n <<= -shift
    q, r = divmod(n, d)
    q += 2*r > d or (2*r == d and q & 1)
    return q if e < -126 else q + ((e+126) << 23)


def output(fn, sign, bound):
    if fn == "exp":
        return bound if sign else 1/bound
    if fn == "sigmoid":
        return (bound if sign else 1)/(1+bound)
    return (1-bound)/(1+bound)


def make_bounds(t):
    a = (2-t)/(2+t)
    b = (12-6*t+t*t)/(12+6*t+t*t)
    return {
        # Bounds depend on t itself rather than the full cell width.
        "pade_11": (a, a+t**3/12),
        "pade_22": (b-t**5/720, b),
    }


def check(lib, bits):
    report = {}
    limit = 1 << bits
    stride = 1 << (23-bits)
    for e in range(-31, -3):
        result = {
            key: {fn: {"n": 0, "decisive": 0, "first_ambiguous": None} for fn in FUNC}
            for key in ("pade_11", "pade_22")
        }
        for k in range(limit):
            for offset in (0, (0xc85d61 * (k+1) + e*37) & (stride-1)):
                trail = k * stride + offset
                w = ((e+127) << 23) | trail
                x = F((1 << 23) + trail, 1 << (23-e))
                p_at_x = make_bounds(x)
                p_at_2x = make_bounds(2*x)
                for fn in FUNC:
                    for sign in (0, 1):
                        sw = w | (sign << 31)
                        exact = getattr(lib, "eik_"+fn)(sw)
                        for key, (lo, hi) in (p_at_2x if fn == "tanh" else p_at_x).items():
                            rec = result[key][fn]
                            rec["n"] += 1
                            a, b = sorted((rne(output(fn, sign, lo)), rne(output(fn, sign, hi))))
                            if fn == "tanh":
                                a |= sign << 31
                                b |= sign << 31
                            assert a <= exact <= b, (fn, sw, exact, a, b)
                            if a == b:
                                rec["decisive"] += 1
                            elif rec["first_ambiguous"] is None:
                                rec["first_ambiguous"] = f"{sw:08x}"
        report[str(e)] = result
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output", type=Path)
    ap.add_argument("--bits", default=8, type=int)
    args = ap.parse_args()
    assert 3 <= args.bits <= 10 and sha(PARENT) == PARENT_SHA and sha(HEADER) == HEADER_SHA
    with tempfile.TemporaryDirectory(prefix="eik-r05-wide-", dir=ROOT/".runtime") as td:
        out = Path(td)/("ref.dll" if os.name == "nt" else "libref.so")
        gcc = os.environ.get("CC", "gcc")
        subprocess.run([gcc, "-O2", "-std=c11", "-shared", "-DEIK_SEL=0",
                        "-include", str(HEADER), str(PARENT), "-o", str(out)], check=True)
        lib = ctypes.CDLL(str(out))
        try:
            for fn in FUNC:
                f = getattr(lib, "eik_"+fn)
                f.argtypes, f.restype = [ctypes.c_uint32], ctypes.c_uint32
            data = check(lib, args.bits)
        finally:
            if os.name == "nt":
                import _ctypes
                _ctypes.FreeLibrary(lib._handle)
    receipt = {"scope": "integer interval diagnostic, no target cost and no score",
               "reference_sha256": PARENT_SHA, "header_sha256": HEADER_SHA,
               "bits_per_binade": args.bits, "by_exponent": data, "seed": None}
    args.output.write_text(json.dumps(receipt, indent=2)+"\n", encoding="ascii", newline="\n")
    print(json.dumps({e: data[e] for e in ("-13", "-12", "-10", "-8")}, indent=2))


if __name__ == "__main__":
    main()
