"""Finite obstructions to a mantissa-only two-feature rank lift."""

from decimal import Decimal, localcontext
from fractions import Fraction
import hashlib
from itertools import combinations
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CASES = ("exp+", "exp-", "sigmoid+", "sigmoid-", "tanh")
LANES = tuple((case, e) for case in CASES for e in range(-5, 4))
LAST = 63
STEP_BITS = 17


def two(e):
    return Fraction(2**e) if e >= 0 else Fraction(1, 2**-e)


def ordinal(y):
    """Continuous raw ordinal, incl. exact unequal steps across powers of two."""
    n, d = y.as_integer_ratio()
    e = n.bit_length() - d.bit_length()
    e -= y < two(e)
    assert -126 <= e <= 127
    return ((e + 126) << 23) + y / two(e - 23), e


def exp_interval(x):
    with localcontext(prec=88):
        z = (Decimal(x.numerator) / Decimal(x.denominator)).exp()
        return Fraction(z.next_minus()), Fraction(z.next_plus())


def ranks():
    words = [[] for _ in LANES]
    charts = [[] for _ in LANES]
    for e in range(-5, 4):
        for j in range(LAST + 1):
            x = Fraction(64 + j, 64) * two(e)
            pl, ph = exp_interval(x)
            ql, qh = exp_interval(2*x)
            for case, a, b in (
                ("exp+", pl, ph),
                ("exp-", 1/ph, 1/pl),
                ("sigmoid+", pl/(1+pl), ph/(1+ph)),
                ("sigmoid-", 1/(1+ph), 1/(1+pl)),
                ("tanh", (ql-1)/(ql+1), (qh-1)/(qh+1)),
            ):
                i = LANES.index((case, e))
                u, eu = ordinal(a)
                v, ev = ordinal(b)
                assert round(u) == round(v) and eu == ev
                words[i].append(round(u))
                charts[i].append(eu)
    return words, charts


def affine_free(words):
    return [
        [LAST * y[j] - (LAST-j)*y[0] - j*y[LAST] for j in range(1, LAST)]
        for y in words
    ]


def pivots(a, n):
    """Float is only a search heuristic; never used to assert a certificate."""
    work = np.array(a, dtype=np.float64, copy=True)
    inds = []
    for _ in range(n):
        mag = (work*work).sum(axis=0)
        mag[inds] = -1
        j = int(mag.argmax())
        inds.append(j)
        if mag[j] > 0:
            v = work[:, j].copy()
            work -= np.outer(v, (v @ work) / mag[j])
    return sorted(inds)


def cross(a, b):
    return tuple(a[(i+1)%3]*b[(i+2)%3] - a[(i+2)%3]*b[(i+1)%3] for i in range(3))


def bound3(a):
    """Return the two integer sides of the strict Neumann nonsingularity test."""
    adj_cols = tuple(cross(a[(j+1)%3], a[(j+2)%3]) for j in range(3))
    det = abs(sum(p*q for p, q in zip(a[0], adj_cols[0], strict=True)))
    inv_num = max(sum(abs(x) for x in row) for row in zip(*adj_cols, strict=True))
    return det, 3 * LAST * inv_num


def inverse_norm(a):
    n = len(a)
    work = [
        [*map(Fraction, row), *[Fraction(i == j) for j in range(n)]]
        for i, row in enumerate(a)
    ]
    for j in range(n):
        k = next((k for k in range(j, n) if work[k][j]), None)
        if k is None:
            return None
        work[j], work[k] = work[k], work[j]
        p = work[j][j]
        work[j] = [x / p for x in work[j]]
        for k in range(n):
            if k != j:
                mul = work[k][j]
                work[k] = [x - mul*y for x, y in zip(work[k], work[j], strict=True)]
    return max(sum(abs(x) for x in row[n:]) for row in work)


def describe(indices, cols, words, charts, d, b):
    j_s = [0, *[j+1 for j in cols], LAST]
    return {
        "lanes": [LANES[i] for i in indices],
        "mantissa_nodes": j_s,
        "physical_inputs_positive": [
            [f"{((e+127)<<23) + (j << STEP_BITS):08x}" for j in j_s]
            for _, e in (LANES[i] for i in indices)
        ],
        "raw_RNE_magnitudes": [[f"{words[i][j]:08x}" for j in j_s] for i in indices],
        "observed_true_output_exponent_ranges": [
            [min(charts[i]), max(charts[i])] for i in indices
        ],
        "det_abs": d, "perturbation_threshold": b,
    }


def main():
    words, charts = ranks()
    matrix = affine_free(words)
    f = np.asarray(matrix, dtype=np.float64)
    # Equalize row norms for the pivot heuristic; the final tests use the
    # unscaled integer matrix and the same exact error allowance on every row.
    maxim = np.max(abs(f), axis=1, keepdims=True)
    unit = f / np.maximum(maxim, 1)
    conflicts = []
    best = (-1., None)
    clean = (-1., None)
    clean_nodes = 0
    for ids in combinations(range(len(LANES)), 3):
        js = pivots(unit[list(ids), :], 3)
        a = [[matrix[i][j] for j in js] for i in ids]
        d, b = bound3(a)
        if d <= b:
            continue
        conflicts.append([*ids, *js])
        margin = d / b
        if margin > best[0]:
            best = margin, describe(ids, js, words, charts, d, b)
        if all(min(charts[i]) == max(charts[i]) for i in ids):
            clean_nodes += 1
            if margin > clean[0]:
                clean = margin, describe(ids, js, words, charts, d, b)
    # One stronger witness for all lanes simultaneously, not a search for
    # alternative layouts. Exact Fraction inversion likewise only certifies.
    n = 6
    i_s = pivots(unit.T, n)
    j_s = pivots(unit[i_s, :], n)
    inv = inverse_norm([[matrix[i][j] for j in j_s] for i in i_s])
    eta = None if inv is None else inv * (n*LAST)
    higher = None if eta is None or eta >= 1 else {
        "order": n, "lane_indices": i_s, "column_indices": j_s,
        "neumann_norm_bound": [eta.numerator, eta.denominator],
        "lanes": [LANES[i] for i in i_s],
    }
    result = {
        "scope": "fixed full-lane raw rank layout; exact finite obstruction, not speed or gate",
        "layout_sha256": hashlib.sha256((HERE/"LAYOUT.md").read_bytes()).hexdigest(),
        "lane_order": LANES,
        "mantissa_grid_last": LAST, "mantissa_grid_step_bits": STEP_BITS,
        "raw_word_rows": words, "true_exponent_rows": charts,
        "n_tested_triples": len(list(combinations(LANES, 3))),
        "conflict_encoding": "lane_indices[3], affine_free_column_indices[3]; column k uses mantissa node k+1",
        "conflicts": conflicts, "conflicts_no_seams_at_all_witnessed_nodes": clean_nodes,
        "strong_example": best[1], "strong_no_seam_example": clean[1],
        "higher_rank_witness": higher,
    }
    (HERE/"screen.json").write_text(json.dumps(result, ensure_ascii=True, separators=(",", ":"))+"\n",
                                  encoding="ascii")
    print(len(words) * (LAST+1), "ranks,", len(conflicts), "conflicts,", clean_nodes, "no seams")
    print("higher rank:", None if higher is None else (n, float(eta)))
    for lab, x in (("strong", best[1]), ("without seams", clean[1])):
        if x is not None:
            print(lab, x["lanes"], "margin", x["det_abs"] / x["perturbation_threshold"])


if __name__ == "__main__":
    main()
