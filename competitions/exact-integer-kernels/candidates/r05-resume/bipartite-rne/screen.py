"""Reject common low transforms by exact certificates, even with free real coefficients."""

import argparse
import ctypes as ct
from contextlib import contextmanager
from fractions import Fraction
import hashlib
import itertools
import json
import os
from pathlib import Path
import subprocess
import tempfile
from time import perf_counter

import numpy as np

HERE = Path(__file__).resolve().parent
HEADER = HERE.parents[4] / ".runtime/eik-r01/eik.h"
PUBLIC50 = HERE.parents[1] / "r03-90m/analysis/public-champion-50.c"
REFS = {
    HEADER: "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca",
    PUBLIC50: "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3",
}
H = 1 << 23
NAMES = ("sigmoid+", "sigmoid-", "tanh(x/2)", "exp+", "exp-")
DIRECTION = (1, -1, 1, 1, -1)
BASE = (0x3f800000, 0xbf800000, 0x3f000000, 0x3f800000, 0xbf800000)
FLAGS = ("-std=c11", "-O2", "-ffreestanding", "-fno-builtin", "-ftrivial-auto-var-init=zero",
         "-fsanitize=undefined", "-fsanitize-undefined-trap-on-error", "-ftrapv")
WORD = ct.POINTER(ct.c_uint32)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_json(name, result):
    (HERE / name).write_bytes((json.dumps(result, indent=2) + "\n").encode("ascii"))


class Bound(ct.Structure):
    _fields_ = [("num", ct.c_int64), ("den", ct.c_int64), ("lo", ct.c_uint32), ("hi", ct.c_uint32)]


class Slopes(ct.Structure):
    _fields_ = [("lower", Bound), ("upper", Bound), ("constraints", ct.c_uint64)]


@contextmanager
def native():
    for p, h in REFS.items():
        assert sha(p.read_bytes()) == h, p
    cc = os.environ.get("CC", "gcc")
    version = subprocess.check_output([cc, "--version"], text=True).splitlines()[0]
    with tempfile.TemporaryDirectory(dir=HERE, prefix="native-") as tmp:
        work = Path(tmp)
        env = os.environ | {k: tmp for k in ("TEMP", "TMP", "TMPDIR")}

        def invoke(*args):
            subprocess.run([cc, *map(str, args)], cwd=work, env=env, check=True, timeout=45)

        objs = []
        for e in (0, 1):
            p = work / f"p50_{e}.o"
            names = [f"-Deik_{f}=s{e}_{f}" for f in ("exp", "sigmoid", "tanh")]
            invoke(*FLAGS, f"-DEIK_SEL={e}", *names, "-include", HEADER, "-c", PUBLIC50, "-o", p)
            objs.append(p)
        helper = work / "screen.o"
        invoke(*FLAGS, "-Wall", "-Wextra", "-Werror", "-c", HERE / "screen.c", "-o", helper)
        obj = work / ("probe.dll" if os.name == "nt" else "probe.so")
        invoke("-shared", "-static-libgcc", *objs, helper, "-o", obj)
        lib = ct.CDLL(str(obj))
        lib.projection.argtypes = [ct.c_uint, WORD]
        lib.projection.restype = ct.c_uint32
        lib.slope_screen.argtypes = [WORD, WORD, ct.c_int, ct.c_int, ct.c_uint32, ct.c_uint, ct.POINTER(Slopes)]
        lib.slope_screen.restype = None
        try:
            yield lib, version
        finally:
            if os.name == "nt":
                from _ctypes import FreeLibrary
                FreeLibrary(lib._handle)


def outputs(lib):
    out = np.empty((len(NAMES), H), dtype="<u4")
    stats = {}
    for lane, y in enumerate(out):
        fail = lib.projection(lane, y.ctypes.data_as(WORD))
        assert fail == 0, (NAMES[lane], hex(BASE[lane] + fail - 1))
        cmp = np.greater_equal if DIRECTION[lane] > 0 else np.less_equal
        assert cmp(y[1:], y[:-1]).all()
        start, end = int(y[0]), int(y[-1])
        assert 0 < min(start, end) <= max(start, end) < 0x7f800000
        assert abs(start - end) < 1 << 25  # enough margin for int64 cross-products in screen.c
        edges = np.flatnonzero((y[1:] >> 23) != (y[:-1] >> 23)) + 1
        stats[NAMES[lane]] = {"sha256_le_u32": sha(memoryview(y)), "words": H,
                             "range": [hex(start), hex(end)], "output_binade_edges_u": list(map(int, edges))}
    return out, stats


def exp_box(x):
    # Positive rational Taylor remainder, valid for 1 <= x <= 2.
    assert 1 <= x <= 2
    n = 32
    term = total = Fraction(1)
    for k in range(1, n + 1):
        term *= x / k
        total += term
    return total, total + term * x / (n + 1) / (1 - x / (n + 2))


def value_box(lane, u):
    a, b = exp_box(Fraction(H + u, H))
    return ((a / (1 + a), b / (1 + b)),
            (1 / (1 + b), 1 / (1 + a)),
            ((a - 1) / (a + 1), (b - 1) / (b + 1)),
            (a, b), (1 / b, 1 / a))[lane]


def p2(k):
    return Fraction(1 << k) if k >= 0 else Fraction(1, 1 << -k)


def rne(y):
    k = y.numerator.bit_length() - y.denominator.bit_length()
    if y < p2(k):
        k -= 1
    m = round(y * p2(23 - k))
    assert 1 << 23 <= m <= 1 << 24 and -126 <= k <= 125
    return ((k + 126) << 23) + m


def check_word(lane, u, raw):
    lo, hi = value_box(lane, u)
    assert rne(lo) == raw == rne(hi), (NAMES[lane], hex(BASE[lane] + u), hex(raw))


def natural_rows(stats, lane, k, extras):
    n = H >> k
    ids = {(n - 1) * j // 8 for j in range(9)}
    if extras:
        for u in stats[NAMES[lane]]["output_binade_edges_u"]:
            ids.update(((u - 1) >> k, u >> k))
    return sorted(ids)


class Screen:
    def __init__(self, lib, out, stats, k):
        self.lib, self.out, self.stats = lib, out, stats
        self.k, self.n = k, 1 << k
        self.memo = {}

    def ends(self, lane, i):
        s, n = i << self.k, self.n
        return int(self.out[lane][s]), int(self.out[lane][s + n - 1])

    def clean(self, lane, i):
        a, b = self.ends(lane, i)
        return a >> 23 == b >> 23

    def find(self, lane, row, lane2, row2):
        key = (lane, row, lane2, row2)
        if key not in self.memo:
            self.memo[key] = self.test(*key)
        return self.memo[key]

    def test(self, lane, row, lane2, row2):
        if len(set(self.ends(lane, row))) < 2 or len(set(self.ends(lane2, row2))) < 2:
            return None, 0
        base, base2 = row << self.k, row2 << self.k
        a = self.out[lane][base:]
        b = self.out[lane2][base2:]
        st = Slopes()
        self.lib.slope_screen(a.ctypes.data_as(WORD), b.ctypes.data_as(WORD), DIRECTION[lane], DIRECTION[lane2],
                              self.n, int(self.k <= 8), ct.byref(st))
        l, r = st.lower, st.upper
        if r.den == 0 or l.num * r.den < r.num * l.den:
            return None, st.constraints

        def bound(ep, lower):
            j0, j1 = ep.lo, ep.hi
            assert j0 < j1 < self.n
            aa, bb = [[int(y[j0]), int(y[j1])] for y in (a, b)]
            for jl, orig, words in ((lane, base, aa), (lane2, base2, bb)):
                for j, val in zip((j0, j1), words, strict=True):
                    check_word(jl, orig + j, val)
            da, db = DIRECTION[lane] * (aa[1] - aa[0]), DIRECTION[lane2] * (bb[1] - bb[0])
            d = 1 if lower else -1
            assert da >= 0 and db >= 0 and (ep.num, ep.den) == (db - d, da + d)
            return {"residuals": [j0, j1], "raw_y": [[hex(z) for z in x] for x in (aa, bb)],
                    "delta": [da, db], "ratio": [ep.num, ep.den]}

        return {"lanes": [NAMES[lane], NAMES[lane2]], "rows": [row, row2],
                "input_starts": [hex(BASE[lane] + base), hex(BASE[lane2] + base2)],
                "endpoint_output_exp": [[x >> 23 for x in self.ends(ln, ri)]
                                        for ln, ri in ((lane, row), (lane2, row2))],
                "strict_lower": bound(l, True), "strict_upper": bound(r, False),
                "cross_product_gap": l.num * r.den - r.num * l.den}, st.constraints

    def within(self, lane, regime):
        # clean_same_exp also grants one transform per output binade, for
        # all complete rows in that binade. It excludes crossing rows.
        strict = regime == "clean_same_exp"
        rs = natural_rows(self.stats, lane, self.k, extras=not strict)
        pairs = sorted(itertools.combinations(rs, 2), key=lambda z: z[0] - z[1])
        tested, count = 0, 0
        for i, h in pairs:
            if strict and (not self.clean(lane, i) or not self.clean(lane, h) or
                           self.ends(lane, i)[0] >> 23 != self.ends(lane, h)[0] >> 23):
                continue
            match, scanned = self.find(lane, i, lane, h)
            tested += int(scanned != 0)
            count += scanned
            if match:
                return {"refuted": True, "pairs_tested": tested, "secants_tested": count, "witness": match}
        return {"refuted": False, "pairs_tested": tested, "secants_tested": count}

    def cross(self):
        # Even per-projection A/P (or sign) may change arbitrarily, while L
        # is common. Try clean representative rows before any edge effect.
        count, npairs = 0, 0
        for a, b in itertools.combinations(range(5), 2):
            aa = natural_rows(self.stats, a, self.k, extras=False)
            bb = natural_rows(self.stats, b, self.k, extras=False)
            for i, j in itertools.product(aa, bb):
                if self.k < 23 and (not self.clean(a, i) or not self.clean(b, j)):
                    continue
                hit, scanned = self.find(a, i, b, j)
                count += scanned
                npairs += int(scanned != 0)
                if hit:
                    return {"refuted": True, "pairs_tested": npairs, "secants_tested": count, "witness": hit}
        return {"refuted": False, "pairs_tested": npairs, "secants_tested": count}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--bits", type=int, nargs="+", default=list(range(2, 24)))
    opts = ap.parse_args()
    assert all(2 <= k <= 23 for k in opts.bits) and len(set(opts.bits)) == len(opts.bits)
    start = perf_counter()
    with native() as (lib, gcc):
        out, stats = outputs(lib)
        res = {}
        for k in opts.bits:
            s = Screen(lib, out, stats, k)
            modes = ("raw", "clean_same_exp")
            res[k] = {mode: {name: s.within(lane, mode) for lane, name in enumerate(NAMES)}
                      for mode in modes}
            res[k]["common_all_five"] = s.cross()
            msg = {mode: [name for name in NAMES if res[k][mode][name]["refuted"]] for mode in modes}
            print(k, msg, "cross:", res[k]["common_all_five"]["refuted"], flush=True)
    write_json("screen.json", {"scope": "all words of five natural projections; finite row-pair searches, only"
                                        " negative certificates are proofs",
                                "selector_words_compared": 5 * H, "projections": stats, "results": res,
                                "compiler": gcc, "flags": FLAGS, "elapsed_seconds": round(perf_counter() - start, 3),
                                "sha256": {p.name: sha(p.read_bytes()) for p in (*REFS, HERE / "screen.c", Path(__file__))}})


if __name__ == "__main__":
    main()
