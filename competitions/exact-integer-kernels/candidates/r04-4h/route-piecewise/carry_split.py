"""Falsify a disjoint bit split with two additive tables and a bounded carry."""

from argparse import ArgumentParser
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
import json
import os

from gate import FN, HI, LO, RN, bounds, mass, mid, value


PARENT_HASH = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
CAP = 65536
EXPONENTS = range(125, 130)  # five complete input binades [0.25, 8)
N = 23
ALL = (1 << N) - 1
ANCHORS = (0, ALL, 0x555555, 0x2aaaaa)
HOST = """
#include <stdio.h>
#include <stdint.h>
#include <inttypes.h>
uint32_t eik_exp(uint32_t);
uint32_t eik_tanh(uint32_t);
uint32_t eik_sigmoid(uint32_t);
int main(void) {
    uint32_t w;
    unsigned int fn;
    while (scanf("%u %" SCNx32, &fn, &w) == 2) {
        uint32_t y = fn == 0 ? eik_exp(w) : fn == 1 ? eik_tanh(w) : eik_sigmoid(w);
        printf("%08" PRIx32 "\\n", y);
    }
    return 0;
}
"""


def read_parent(queries):
    base = Path(__file__).resolve().parent
    parent = base.parents[1] / "r03-90m" / "analysis" / "public-champion-50.c"
    if sha256(parent.read_bytes()).hexdigest() != PARENT_HASH:
        raise ValueError("unexpected public #50 source hash")
    stdin = "".join(f"{i} {w:08x}\n" for i, w in queries)
    with TemporaryDirectory(dir=base) as tmp:
        exe = Path(tmp) / ("carry-oracle.exe" if os.name == "nt" else "carry-oracle")
        run(["gcc", "-O2", "-std=c11", "-include", "stdint.h", "-DEIK_SEL=1", str(parent),
             "-x", "c", "-", "-o", str(exe)], check=True, input=HOST, text=True)
        lines = run([str(exe)], check=True, input=stdin, capture_output=True, text=True).stdout.splitlines()
    return dict(zip(queries, (int(y, 16) for y in lines), strict=True))


def check_mp(i, w, y):
    """Independent strict RNE midpoint enclosure for selected #50 outputs."""
    neg = bool(w >> 31)
    r = value(w & 0x7fffffff)
    if neg and FN[i] != "tanh":
        r = -r
    if FN[i] == "tanh":
        if bool(y >> 31) != neg:
            raise AssertionError("incorrect tanh sign")
        y &= 0x7fffffff
        r *= 2
    lo = Fraction(RN.next_minus(RN.exp(bounds(r, LO))))
    hi = Fraction(RN.next_plus(RN.exp(bounds(r, HI))))
    if FN[i] == "tanh":
        lo, hi = (lo - 1) / (lo + 1), (hi - 1) / (hi + 1)
    elif FN[i] == "sigmoid":
        lo, hi = lo / (1 + lo), hi / (1 + hi)
    if not mid(y, False) < lo <= hi < mid(y, True):
        raise AssertionError(f"independent RNE enclosure failed: {FN[i]} {w:08x} {y:08x}")


def signed_word(x):
    return (x + (1 << 31)) % (1 << 32) - (1 << 31)


def squares(prefix, i, j):
    for anchor in ANCHORS:
        lo = (prefix | anchor) & ~(1 << i | 1 << j)
        yield lo, lo | (1 << i), lo | (1 << j), lo | (1 << i) | (1 << j)


def distance(ys):
    a, b, c, d = ys
    return signed_word(a - b - c + d)


def grab(values, i, ws):
    return tuple(values[i, w] for w in ws)


def hexwords(xs):
    return [f"{x:08x}" for x in xs]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--carry-max", type=int, default=2, choices=(1, 2),
                        help="allow arbitrary C in [0, max]; 2 includes rounding two fractional terms")
    cmax = parser.parse_args().carry_max
    pairs = list(combinations(range(N), 2))
    cases = list((i, s, e) for i in range(len(FN)) for s in (0, 1) for e in EXPONENTS)
    prefixes = {(i, s, e): (s << 31) | (e << 23) for i, s, e in cases}
    query = sorted({(i, w) for case, pre in prefixes.items() for i in (case[0],)
                    for a, b in pairs for square in squares(pre, a, b) for w in square})
    values = read_parent(query)
    audit = set()
    rows = []
    spans = []
    for i, s, e in cases:
        pre = prefixes[i, s, e]
        candidates = []
        for a, b in pairs:
            for ws in squares(pre, a, b):
                ys = grab(values, i, ws)
                delta = distance(ys)
                if abs(delta) > 2 * cmax:
                    candidates.append((abs(delta), a, b, delta, ws, ys))
        # Each edge forbids splitting its endpoints. Select a strong spanning
        # forest (sufficient witnesses), but do not fit any table entries.
        group = [[b] for b in range(N)]
        tree = []
        for _, a, b, delta, ws, ys in sorted(candidates, reverse=True):
            ga, gb = group[a], group[b]
            if ga is not gb:
                ga.extend(gb)
                for bit in gb:
                    group[bit] = ga
                tree.append({"bits": [a, b], "w": hexwords(ws), "y": hexwords(ys), "mixed": delta})
                audit.update((i, w) for w in ws)
        big = sorted(max(group, key=len))
        # Hold the opposite key fixed. Let this component range from all zero
        # to all one. A direct A entry plus its bounded carry accounts for span.
        ws = pre, pre | sum(1 << b for b in big)
        spans.extend((i, w) for w in ws)
        rows.append({"function": FN[i], "sign": s, "exponent": e - 127,
                     "component": big, "tree": tree, "span_words": hexwords(ws)})

    query_span = sorted(set(spans) - values.keys())
    values.update(read_parent(query_span))
    audit.update(spans)
    for i, w in sorted(audit):
        check_mp(i, w, values[i, w])
    blocked_mass = defaultdict(float)
    for (i, s, e), row in zip(cases, rows, strict=True):
        ys = grab(values, i, tuple(int(w, 16) for w in row["span_words"]))
        span = abs(signed_word(ys[1] - ys[0]))
        bits = max(0, span - cmax).bit_length()
        # A table with fixed b-bit payload per dense projected key and a
        # fixed base needs this many bytes even with ideal bit-packing.
        n = len(row["component"])
        size = ((1 << n) * bits + 7) // 8
        row.update(span_outputs=hexwords(ys), span=span, payload_bits_at_least=bits,
                   dense_bytes_at_least=size)
        if n == N or size > CAP:
            blocked_mass[FN[i]] += mass(FN[i], s, e << 23, (e + 1) << 23, "typical")
    print(json.dumps({"carry_max": cmax, "parent_sha256": PARENT_HASH, "parent_words": len(values),
                      "certified_rne_words": len(audit),
                      "typical_mass_blocked_by_nonempty_split_or_size": dict(blocked_mass),
                      "cases": rows}, indent=2))


if __name__ == "__main__":
    main()
