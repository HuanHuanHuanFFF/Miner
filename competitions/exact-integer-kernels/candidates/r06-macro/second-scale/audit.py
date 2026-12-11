"""Independent interval reference and exhaustive (unpruned) price replay."""

from fractions import Fraction as Q
from hashlib import sha256
from itertools import permutations, product
import json
import math
from pathlib import Path

import numpy as np

import budget

HERE = Path(__file__).resolve().parent
TICKS = 1 << 192
TERMS = 256


def ceil_div(n, d):
    return (n + d - 1) // d


def directed_exponential(x):
    """No Decimal or library exp. Sum directed positive Taylor terms."""
    assert 0 < x <= 32
    p, q = x.numerator, x.denominator
    a = b = lo = hi = TICKS
    for k in range(1, TERMS+1):
        a = (a*p) // (q*k)
        b = ceil_div(b*p, q*k)
        lo += a
        hi += b
    u = ceil_div(b*p, q*(TERMS+1))
    # First omitted term is at most u ticks; all ratios thereafter <= 32/258.
    hi += ceil_div(u*(TERMS+2), TERMS+2-32)
    return Q(lo, TICKS), Q(hi, TICKS)


def ieee_rne(x):
    """Compute IEEE RNE by scaled significand integer quotient and remainder."""
    n, d = x.numerator, x.denominator
    assert n > 0
    e = n.bit_length() - d.bit_length()
    scaled_n = n << max(-e, 0)
    scaled_d = d << max(e, 0)
    if scaled_n < scaled_d:
        scaled_n <<= 1
        e -= 1
    assert -126 <= e < 127 and scaled_d <= scaled_n < 2*scaled_d
    y, r = divmod(scaled_n << 23, scaled_d)
    y += (2*r > scaled_d or (2*r == scaled_d and (y & 1)))
    return ((e+126) << 23) + y, e


def reread_ranks(cert):
    all_w, all_e = {}, {}
    for e in range(-5, 4):
        for m in range(64):
            x = Q((64+m) << max(e, 0), 64 << max(-e, 0))
            pl, ph = directed_exponential(x)
            ql, qh = directed_exponential(2*x)
            sl, sh = 1/(1+ph), 1/(1+pl)
            cases = {
                "exp+": (pl, ph), "exp-": (1/ph, 1/pl),
                "sigmoid+": (1-sh, 1-sl), "sigmoid-": (sl, sh),
                "tanh": (1-2/(1+ql), 1-2/(1+qh)),
            }
            for c, (a, b) in cases.items():
                y, E = ieee_rne(a)
                assert ieee_rne(b) == (y, E)
                all_w.setdefault((c, e), []).append(y)
                all_e.setdefault((c, e), []).append(E)
    w = [all_w[tuple(lane)] for lane in cert["lane_order"]]
    assert w == cert["raw_word_rows"]
    assert [all_e[tuple(lane)] for lane in cert["lane_order"]] == cert["true_exponent_rows"]
    return w


def determinant(a):
    n = len(a)
    return sum(s * math.prod(a[i][j] for i, j in enumerate(p)) for p, s in signed_perms(n))


PERMS = {}


def signed_perms(n):
    if n not in PERMS:
        PERMS[n] = []
        for p in permutations(range(n)):
            s = 1 - 2*(sum(p[i] > p[j] for i in range(n) for j in range(i+1, n)) % 2)
            PERMS[n].append((p, s))
    return PERMS[n]


def bound(a, width=63):
    n = len(a)
    c = [
        [
            (-1)**(i+j) * determinant([row[:j]+row[j+1:] for k, row in enumerate(a) if k != i])
            for j in range(n)
        ]
        for i in range(n)
    ]
    return abs(determinant(a)), width*n*max(sum(map(abs, col)) for col in zip(*c, strict=True))


def box_range3(a):
    """Determinant is multi-affine, so check every corner of its error box."""
    ds = []
    for m in product((-63, 63), repeat=9):
        ds.append(determinant([[a[i][j]+m[3*i+j] for j in range(3)] for i in range(3)]))
    lo, hi = min(ds), max(ds)
    assert lo*hi > 0
    return [lo, hi]


def audit_conflicts(cert, words):
    def minor(ids, js):
        return [[63*(words[i][j+1]-words[i][0]) -
                 (j+1)*(words[i][63]-words[i][0]) for j in js] for i in ids]

    triples = set()
    clean = 0
    weakest = (math.inf, None)
    for d in cert["conflicts"]:
        lanes, cols = d[:3], d[3:]
        assert 0 <= lanes[0] < lanes[1] < lanes[2] < len(words)
        assert 0 <= cols[0] < cols[1] < cols[2] < 62
        a = minor(lanes, cols)
        det, rhs = bound(a)
        assert det > rhs > 0
        assert tuple(lanes) not in triples
        triples.add(tuple(lanes))
        if all(len(set(cert["true_exponent_rows"][i])) == 1 for i in lanes):
            clean += 1
        if det/rhs < weakest[0]:
            weakest = (det/rhs, a)
    assert clean == cert["conflicts_no_seams_at_all_witnessed_nodes"]
    n6 = cert["higher_rank_witness"]
    ids, cols = n6["lane_indices"], n6["column_indices"]
    d, rhs = bound(minor(ids, cols))
    assert Q(rhs, d) == Q(*n6["neumann_norm_bound"]) < 1
    corners = {"weakest_norm_certificate": box_range3(weakest[1])}
    for k in ("strong_example", "strong_no_seam_example"):
        w = cert[k]
        ids = [cert["lane_order"].index(l) for l in w["lanes"]]
        cols = [j-1 for j in w["mantissa_nodes"][1:-1]]
        a = minor(ids, cols)
        assert bound(a) == (w["det_abs"], w["perturbation_threshold"])
        corners[k] = box_range3(a)
    return triples, clean, corners


def legal_subsets(triples, n):
    """All masks, including nonmaximal ones, no objective-based pruning."""
    forbidden = {}
    for a, b, c in triples:
        forbidden[a,b] = forbidden.get((a,b), 0) | (1 << c)
    masks = []

    def add(rest, used, word):
        masks.append(word)
        while rest:
            bit = rest & -rest
            rest ^= bit
            i = bit.bit_length()-1
            ban_more = 0
            for j in used:
                ban_more |= forbidden.get((j,i), 0)
            add(rest & ~ban_more, (*used, i), word | bit)

    add((1<<n)-1, (), 0)
    return (np.array(masks, dtype=np.uint64)[:, None] >> np.arange(n, dtype=np.uint64) & 1)


def audit_prices(triples, screen):
    cost_data, _ = budget.read_dev()  # frozen strata weights and same #50 prices
    all_masks = legal_subsets(triples, len(screen["lane_order"]))
    published = json.loads((HERE/"budget.json").read_bytes())
    for label, plan in budget.PRICE.items():
        factors = []
        for t in budget.TARGETS:
            old, base, gains = budget.prices(cost_data, t, plan)
            vals = ((base - all_masks @ gains) / old)
            assert np.min(vals) > 0
            logs = np.log(vals) @ budget.WT
            result = published["scenarios"][label]["per_target"][t]
            f = math.exp(float(logs.min()))
            assert abs(f-result["conditional_instruction_factor_no_size"]) < 2e-12
            factors.append(f)
        r = math.sqrt(math.prod(factors))
        size = (73728**2 / ((65536+18960)*(65536+20500)))**.25
        assert abs(r*size-published["scenarios"][label]["new_package_8KiB_factor"]) < 2e-12
    return len(all_masks)


def audit_rne():
    points = 0
    for n in range(-4096, 4096):
        assert (n+3+((n>>3)&1))>>3 == round(Q(n, 8))
        points += 1
    for e in range(-32, 32):
        # Two adjacent binades have different ULPs; confirm both midpoint
        # parities and both sides of the shared boundary.
        p2 = Q(1 << max(e, 0), 1 << max(-e, 0))
        w = (e+127) << 23
        for k in (-2, -1, 0, 1):
            step = p2/(2**(24 if k < 0 else 23))
            a = p2+k*step
            for p in range(5):
                assert ieee_rne(a+Q(p, 4)*step)[0] == round(w+k+Q(p, 4))
                points += 1
    return points


def main():
    path = HERE/"screen.json"
    scr = json.loads(path.read_bytes())
    assert sha256((HERE/"LAYOUT.md").read_bytes()).hexdigest() == scr["layout_sha256"]
    w = reread_ranks(scr)
    tr, clean, corners = audit_conflicts(scr, w)
    subsets = audit_prices(tr, scr)
    result = {
        "status": "PASS",
        "independent_exp_positive_fixed_point_bits": 192,
        "positive_taylor_terms_after_constant": TERMS,
        "RNE_and_true_exponent_pairs_reproduced": sum(map(len, w)),
        "strict_minor_witnesses_replayed": len(tr),
        "witnesses_without_seams_on_the_grid": clean,
        "determinant_error_box_ranges_at_all_512_corners": corners,
        "higher_order_witness_replayed": 6,
        "q3_RNE_and_binade_seam_controls": audit_rne(),
        "all_legal_masks_exhausted_no_cost_pruning": subsets,
        "validated_box_and_cost_receipts": {
            name: sha256((HERE/name).read_bytes()).hexdigest()
            for name in ("LAYOUT.md", "screen.json", "budget.json")
        },
        "scope": "independent mathematical reference and finite model replay, no candidate C or gate",
    }
    (HERE/"audit.json").write_text(json.dumps(result, indent=2)+"\n", encoding="ascii")
    print("PASS:", len(tr), "minors,", clean, "no seams,", subsets, "subsets")


if __name__ == "__main__":
    main()
