"""Certified shape sharing under fixed vs curvature-normalized exp tiles."""

from decimal import Decimal, localcontext
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import sys

M = 1 << 23
Q32 = 1 << 32
EPS = F(1, 32)
D = 128
C = F(7, 16)


def p2(n):
    return F(2) ** n


def exp_box(x):
    with localcontext() as ctx:
        ctx.prec = 68
        q = (Decimal(x.numerator) / Decimal(x.denominator)).exp()
        return F(q.next_minus()), F(q.next_plus())


def normal(x):
    lo, hi = exp_box(x)
    e = lo.numerator.bit_length() - lo.denominator.bit_length()
    e -= lo < p2(e)
    assert p2(e) <= lo < hi < p2(e + 1)
    s = p2(23 - e)
    return lo * s, hi * s


def fixed():
    h = F(1, 128)
    a, b = (v - 1 for v in exp_box(h / 2))
    smin, smax = 8 * EPS / b**2, 8 * EPS / a**2
    starts = []
    excluded = 0
    for k in range(-1024, 1024):
        x = k * h
        if not (x + h <= -F(1, 8) or x >= F(1, 8)):
            continue
        l, u = normal(x)
        if u * (1 + b)**2 >= 2 * M:
            excluded += 1
        else:
            starts.append((l, u, k))
    starts.sort()
    representatives = []
    for row in starts:
        if not representatives or row[0] - representatives[-1][1] > smax:
            representatives.append(row)
        else:
            assert row[1] - representatives[-1][0] <= smin
    # The groups each have spread <= smin and the selected representatives
    # are pairwise separated by > smax. Exact for the spread test, not G fit.
    def ceiling(v):
        return -((-v.numerator) // v.denominator)
    assert ceiling(M / smax) == ceiling(M / smin)
    return {
        "width": str(h), "eligible_tiles": len(starts), "skipped_binade_crossings": excluded,
        "certified_minimum_banks_for_spread_condition": len(representatives),
        "representative_tile_indices": [r[2] for r in representatives],
        "spread_max_ulp": float(smax),
        "dense_full_mantissa_interval_hypothetical_count": ceiling(M / smax),
    }


def width_in_words(a, dx):
    # Proposal only: the precision claims are based on the later interval
    # evaluations of the snapped width, not on the accuracy of ln/sqrt here.
    with localcontext() as ctx:
        ctx.prec = 60
        ld = Decimal(a.numerator) / Decimal(a.denominator)
        step = Decimal(dx.numerator) / Decimal(dx.denominator)
        return int(round(2 * (1 + (Decimal(D) / ld).sqrt()).ln() / step))


def normalized():
    raw = []
    candidate_words, skipped_words = 0, 0
    maximum, maximum_shape, witness = F(0), F(0), None
    minimum_width, maximum_width = M, 0
    for sign in (0, 1):
        for e in range(-3, 3):
            start, dx = (-p2(e + 1) if sign else p2(e)), p2(e - 23)
            i = 0
            while i < M:
                a, b = normal(start + i * dx)
                w = width_in_words((a + b) / 2, dx)
                assert 0 < w < M
                if i + w > M:
                    skipped_words += M - i
                    break
                qlo, qhi = (v - 1 for v in exp_box(w * dx / 2))
                if b * (1 + qhi)**2 >= 2 * M:
                    skipped_words += w
                    i += w
                    continue
                gap2 = max(abs(a * qlo**2 - D), abs(b * qhi**2 - D))
                gap3 = max(abs(a * qlo**3 - C), abs(b * qhi**3 - C))
                tail = b * qhi**4 / (12 * (1 - qhi))
                shape = gap2 / 2 + gap3 / 12 + tail
                # S = floor(log2(w)) - 15, clipped: z=(word-in-tile)>>S.
                # R=floor(2^(32+S)/w), p=z*R fits one unsigned low multiply.
                # ((p>>15)+1)>>1 rounds the approximate coordinate to Q16.
                shift = max(0, w.bit_length() - 16)
                u = (w - 1) >> shift
                reciprocal = (Q32 << shift) // w
                assert 0 < reciprocal < Q32 and u * reciprocal < Q32
                ferr = F((1 << shift) - 1, w) + F(u, Q32) + F(1, 1 << 17)
                total = shape + (2 * D + 2 * C / 3) * ferr
                assert total < EPS, (sign, e, i, w, float(total))
                maximum_shape = max(maximum_shape, shape)
                if total > maximum:
                    maximum = total
                    witness = [sign, e, i, w, shift, reciprocal]
                minimum_width, maximum_width = min(minimum_width, w), max(maximum_width, w)
                raw.append([sign, e, i, w, shift, reciprocal])
                candidate_words += w
                i += w
    assert candidate_words + skipped_words == 12 * M
    return {
        "tiles": len(raw), "candidate_input_words": candidate_words, "skipped_input_words": skipped_words,
        "tile_width_input_words": [minimum_width, maximum_width],
        "max_shape_only_absolute_error_ulp": float(maximum_shape),
        "max_with_c32_q16_coordinate_error_ulp": float(maximum),
        "worst_tile": witness,
        "tile_params_sha256": sha256(json.dumps(raw, separators=(",", ":")).encode()).hexdigest(),
    }


if __name__ == "__main__":
    result = {
        "scope": "continuous additive profile under free exact per-tile affine terms; not a runtime kernel",
        "fixed_width": fixed(),
        "normalized_width": normalized(),
    }
    msg = json.dumps(result, indent=2) + "\n"
    Path(sys.argv[1]).write_bytes(msg.encode("ascii"))
    print({**result, "fixed_width": {k: v for k, v in result["fixed_width"].items()
                                   if k != "representative_tile_indices"}})
