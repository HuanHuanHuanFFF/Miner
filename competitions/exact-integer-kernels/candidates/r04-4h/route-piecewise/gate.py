"""Independent RNE-edge / dispatch feasibility probe. Python standard library only."""

from collections import defaultdict
from decimal import Context, Decimal, ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_EVEN
from fractions import Fraction as Q
from math import erfc, exp, log, sqrt
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
import argparse
import json
import os


# Round rational arguments outwards before ln. Decimal ln and exp are correctly
# rounded HALF_EVEN; one adjacent Decimal in each direction encloses the result.
RN = Context(prec=96, rounding=ROUND_HALF_EVEN)
LO = Context(prec=96, rounding=ROUND_FLOOR)
HI = Context(prec=96, rounding=ROUND_CEILING)
NAN = 0x7f800000
TARGET = 6.557081889669365
FN = ("exp", "tanh", "sigmoid")


def dyadic(n):
    return Q(2) ** n


def value(w):
    """Exact nonnegative finite binary32 word as rational."""
    e, f = w >> 23, w & 0x7fffff
    assert 0 <= e < 255
    return (f + (0x800000 if e else 0)) * dyadic(max(e, 1) - 150)


def mid(w, upper):
    if upper and w == 0x7f7fffff:
        return dyadic(128) - dyadic(103)
    return (value(w) + value(w + (1 if upper else -1))) / 2


def bounds(q, ctx):
    return ctx.divide(Decimal(q.numerator), Decimal(q.denominator))


def logarithm(q, scale=1):
    a = Q(RN.next_minus(RN.ln(bounds(q, LO)))) * scale
    b = Q(RN.next_plus(RN.ln(bounds(q, HI)))) * scale
    return min(a, b), max(a, b)


def word_cut(interval):
    """First word w > cut, finite threshold; reject unresolved equality."""
    a, b = interval
    l, r = 0, NAN
    while l < r:
        m = (l + r) // 2
        x = value(m)
        if x < a:
            l = m + 1
        elif x > b:
            r = m
        else:
            raise ArithmeticError(f"unresolved threshold at {m:08x}")
    assert 0 < l < NAN and value(l - 1) < a <= b < value(l)
    return l


def d_bnds(x):
    """Enclose x - tanh(x) for the identity boundary (no output rounding)."""
    a = Q(RN.next_minus(RN.exp(bounds(2 * x, LO))))
    b = Q(RN.next_plus(RN.exp(bounds(2 * x, HI))))
    return x - (b - 1) / (b + 1), x - (a - 1) / (a + 1)


def tanh_id_cut():
    # For e <= -13, D(x)=x-tanh(x) < x^3/3 (tanh(t)<t in D's integral
    # of tanh(t)^2). For nonpowers use x < 2^(e+1); for powers use x=2^e.
    assert dyadic(3 * (-13 + 1)) / 3 < dyadic(-13 - 24)
    assert dyadic(3 * -12) / 3 < dyadic(-12 - 25)
    # On subnormals, the same bound at x=2^-126 is far below 2^-150.
    assert dyadic(-378) / 3 < dyadic(-150)
    # D(x)/x is increasing. Half the preceding gap / x never exceeds 2^-24
    # for positive normals. At and above 2^-11, identity never recovers.
    assert d_bnds(dyadic(-11))[0] / dyadic(-11) > dyadic(-24)
    a, b = 0x39800001, 0x3a000000
    # Within this binade and away from the power-of-two endpoint, D grows
    # strictly and the half-gap is constant. Verify both neighbors.
    gap = dyadic(-36)
    while a < b:
        m = (a + b) // 2
        l, r = d_bnds(value(m))
        if r < gap:
            a = m + 1
        elif l > gap:
            b = m
        else:
            raise ArithmeticError(f"unresolved tanh identity at {m:08x}")
    assert 0x39800001 < a < 0x3a000000
    assert d_bnds(value(a - 1))[1] < gap < d_bnds(value(a))[0]
    return a


def cutoffs(k=0):
    """Endpoint envelopes, not a per-output inverse table. k is neighbor count."""
    assert 0 <= k <= 4096
    one, half = 0x3f800000, 0x3f000000

    def logit(y, sign=1):
        return word_cut(logarithm(y / (1 - y), sign))

    def atanh(y):
        return word_cut(logarithm((1 + y) / (1 - y), Q(1, 2)))

    def exp_cut(y, sign=1):
        return word_cut(logarithm(y, sign))

    # Within a monotone RNE run, output bits vary monotonically (use |tanh|).
    # Lower-magnitude edge: first miss; greater-magnitude edge: first hit.
    return {
        "exp": (
            (exp_cut(mid(one + k, True)), exp_cut(mid(0x7f7fffff - k, True))),
            (exp_cut(mid(one - k, False), -1), exp_cut(mid(k, True), -1)),
        ),
        "tanh": (
            (tanh_id_cut(), atanh(mid(one - k, False))),
        ) * 2,
        "sigmoid": (
            (logit(mid(half + k, True)), logit(mid(one - k, False))),
            (logit(mid(half - k, False), -1), logit(mid(k, True), -1)),
        ),
    }


def edge(w):
    """Boundary between binary32 magnitude words w-1 and w under float input rounding."""
    return float(mid(w, False)) if 0 < w < NAN else (0 if w == 0 else float("inf"))


def mass(f, sign, l, r, group):
    if group == "uniform":
        return (r - l) / (1 << 32)
    if group == "wide":
        l, r = max(l, 96 << 23), min(r, 135 << 23)
        return max(0, r - l) / (2 * 39 * (1 << 23))
    assert group == "typical"
    a, b = edge(l), edge(r)

    def half_normal(s):
        return erfc(a / (s * sqrt(2))) - erfc(b / (s * sqrt(2)))

    if f == "exp":
        return (0.9 if sign else 0.1) * half_normal(3)
    return 0.5 * (0.8 * half_normal(3) + 0.2 * half_normal(1))


GROUPS = ("typical", "wide", "uniform")


def exact_mass(cuts, f, g):
    rows = []
    for sign, (lo, hi) in enumerate(cuts[f]):
        rows.append((mass(f, sign, 0, lo, g), mass(f, sign, hi, NAN, g)))
    return {"tiny": sum(r[0] for r in rows), "far": sum(r[1] for r in rows),
            "negative_tiny": rows[1][0], "negative_far": rows[1][1]}


def dispatch(f, g, arch, cut0, cutk, exps, order):
    """Path charges and uncovered mass in the hand-specified classifier family."""
    p_out = 0.
    counts = defaultdict(float)
    for sign, ((lo0, hi0), (lok, hik)) in enumerate(zip(cut0[f], cutk[f])):
        l, h = (e << 23 for e in exps)
        assert l <= lo0 <= lok < hik <= hi0 <= h
        cuts = sorted({0, l, lo0, lok, hik, hi0, h, NAN, 1 << 31})
        for a, b in zip(cuts, cuts[1:]):
            p = mass(f, sign, a, b, g)
            if not p:
                continue
            # Base dispatch through a sign-blind exponent slab. An ideal
            # multi-output transition classifier gets its entire hit for free.
            tiny, far = a < l, h <= a
            if order == "slab-first":
                pre = 5 + int(tiny or far)
            else:
                first = tiny if order == "tiny-first" else far
                pre = (3 if arch == "rv32im" else 4) + (0 if first else 2)
            counts["dispatch"] += p * pre
            if a >= NAN:
                counts["special"] += p
                # Deliberately grant a costless NaN check and cheap direct return.
                direct = 2
            elif a < lok:
                counts["direct"] += p
                direct = 1 if f == "tanh" else 2
            elif a >= hik:
                counts["direct"] += p
                direct = 2
            else:
                counts["core"] += p
                p_out += p
                direct = 0
            counts["post_direct"] += p * direct
    assert abs(sum(counts[k] for k in ("special", "direct", "core")) - 1) < 1e-12
    return dict(counts, p_out=p_out)


def lane_logmean(groups, residual):
    by_group = {g: d["dispatch"] + d["post_direct"] + d["p_out"] * residual
                for g, d in groups.items()}
    return sum(w * log(by_group[g]) for g, w in (("typical", .55), ("wide", .30), ("uniform", .05)))


def proxy(layouts, residual, hard, size):
    """Score-shaped sensitivity number, emphatically not an official S.

    Give each (architecture, function) the best of the supplied layouts.
    This is an oracle choice, not a claim that allowed portable C realizes it.
    """
    terms = [min(lane_logmean(order[a][f], residual) for order in layouts) + .10 * log(hard)
             for a in ARCH for f in FN]
    return sqrt(1 + size / 65536) * exp(sum(terms) / len(terms))


def joint_budget(lanes, hard, size):
    if proxy(lanes, 1., hard, size) >= TARGET:
        return None
    a, b = 1., 100.
    assert proxy(lanes, b, hard, size) > TARGET
    for _ in range(48):
        m = (a + b) / 2
        if proxy(lanes, m, hard, size) < TARGET:
            a = m
        else:
            b = m
    return (a + b) / 2


ARCH = ("rv32im", "thumbv6m")
ORDERS = ("tiny-first", "far-first", "slab-first")


def sensitivity(layouts):
    return {"zero_byte_hard_1_budget": joint_budget(layouts, 1, 0),
            "zero_byte_hard_1_residual_8_proxy": proxy(layouts, 8, 1, 0),
            "4KiB_hard_5_budget": joint_budget(layouts, 5, 4096),
            "4KiB_hard_8_budget": joint_budget(layouts, 8, 4096),
            "4KiB_hard_8_residual_8_proxy": proxy(layouts, 8, 8, 4096)}


def check_parent(c0, ck):
    """Boundary-only independent historical-parent agreement, not full correctness."""
    parent = Path(__file__).resolve().parents[2] / "r03-90m" / "analysis" / "public-champion-50.c"
    if not parent.is_file():
        raise FileNotFoundError(parent)
    test = """
#include <stdio.h>
#include <stdint.h>
#include <inttypes.h>
uint32_t eik_exp(uint32_t);
uint32_t eik_tanh(uint32_t);
uint32_t eik_sigmoid(uint32_t);
int main(void) {
    uint32_t w;
    unsigned fn;
    while (scanf("%u %" SCNx32, &fn, &w) == 2) {
        uint32_t result = fn == 0 ? eik_exp(w) : fn == 1 ? eik_tanh(w) : eik_sigmoid(w);
        printf("%08" PRIx32 "\\n", result);
    }
    return 0;
}
"""
    with TemporaryDirectory(dir=Path(__file__).resolve().parent) as tmp:
        exe = Path(tmp) / ("probe.exe" if os.name == "nt" else "probe")
        checks = []
        for idx, f in enumerate(FN):
            for sign in (0, 1):
                s = sign << 31
                lo, hi = ck[f][sign]
                lo0, hi0 = c0[f][sign]
                words = {0, 1, 0x7fffff, 0x800000, NAN - 1, NAN, NAN + 1, (1 << 31) - 1}
                words.update(v + d for v in (lo, hi, lo0, hi0) for d in range(-2, 3))
                for a in sorted(words):
                    checks.append((idx, f, a | s, a, sign, lo, hi, lo0, hi0))
        expected_inputs = "".join(f"{i} {w:08x}\n" for i, _, w, *_ in checks)
        disagreements = []
        for sel in (0, 1):
            run(["gcc", "-O2", "-std=c11", "-include", "stdint.h", f"-DEIK_SEL={sel}",
                 str(parent), "-x", "c", "-", "-o", str(exe)], check=True, input=test, text=True)
            lines = run([str(exe)], input=expected_inputs, check=True, capture_output=True,
                        text=True).stdout.splitlines()
            for (_, f, w, a, sign, lo, hi, lo0, hi0), y in zip(checks, (int(x, 16) for x in lines),
                                                                strict=True):
                s = sign << 31
                one = 0x3f800000
                tiny = w if f == "tanh" else one if f == "exp" else 0x3f000000
                far = (one | s) if f == "tanh" else (0 if sign else NAN if f == "exp" else one)
                if a > NAN:
                    passed = y == (w | 0x400000)
                else:
                    # For +exp, the upper output band spans +infinity and 4096
                    # finite words; the lower boundary is mid(FLT_MAX-k,+).
                    passed = ((y == tiny) == (a < lo0)
                              and (y == far) == (hi0 <= a)
                              and (abs(y - tiny) <= (0 if f == "tanh" else 4096)) == (a < lo)
                              and (abs(y - far) <= 4096) == (hi <= a))
                if not passed:
                    disagreements.append([sel, f, f"0x{w:08x}", f"0x{y:08x}"])
    return {"tested_per_parent_branch": len(checks), "tested": 2 * len(checks), "disagreements": disagreements}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check-parent", action="store_true", help="also GCC-check edge words against #50")
    args = ap.parse_args()
    c0 = cutoffs()
    c4k = cutoffs(4096)
    exps = {"exp": (102, 134), "tanh": (115, 131), "sigmoid": (103, 134)}
    shared = dict.fromkeys(FN, (102, 134))
    cases = defaultdict(dict)
    for key, ex, ck in (("shared_exact", shared, c0), ("individual_exact", exps, c0),
                        ("individual_oracle_4096_neighbors", exps, c4k)):
        for order in ORDERS:
            lanes = {a: {f: {g: dispatch(f, g, a, c0, ck, ex[f], order) for g in GROUPS}
                         for f in FN} for a in ARCH}
            cases[key][order] = {
                "mean_components": lanes,
                **sensitivity([lanes]),
            }
    oracle = sensitivity([rec["mean_components"] for case in cases.values() for rec in case.values()])
    out = {"target": TARGET, "first_miss_tiny_first_hit_far_positive_negative": {
        f"neighbors_{k}": {f: [[f"0x{w:08x}" for w in pair] for pair in co[f]] for f in FN}
        for k, co in ((0, c0), (4096, c4k))},
        "mass": {f"neighbors_{k}": {f: {g: exact_mass(co, f, g) for g in GROUPS} for f in FN}
                 for k, co in ((0, c0), (4096, c4k))},
        "cases": cases,
        "best_case_per_arch_function_oracle": oracle,
    }
    if args.check_parent:
        out["parent_agreement"] = check_parent(c0, c4k)
    print(json.dumps(out, indent=2))
    if args.check_parent and out["parent_agreement"]["disagreements"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
