"""One affine square, one non-row shift/add exponent, and a dyadic-row bound."""

from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(HERE.parent / "curvature-atlas"))
from screen import exp_box, p2

M, W, Q, U = 1 << 23, 1 << 11, 1 << 21, 1 << 32
BEGIN = 0xbf800000


def digest(data):
    return sha256(data).hexdigest()


def save(path, o):
    path.write_bytes((json.dumps(o, indent=2) + "\n").encode("ascii"))


def log_box(x):
    with localcontext() as ctx:
        ctx.prec = 68
        n = (Decimal(x.numerator) / Decimal(x.denominator)).ln()
        return F(n.next_minus()), F(n.next_plus())


def log2_floor(x):
    assert x > 0
    e = x.numerator.bit_length() - x.denominator.bit_length()
    return e - (x < p2(e))


def binade(box):
    l, h = box
    e = log2_floor(l)
    assert h < p2(e + 1)  # nonzero binary32 inputs in use are not logarithms of powers of two
    return e


def square():
    n, dx = W - 1, F(1, M)
    rows, max_err, max_width, holes, witnesses = [], F(0), 0, Counter(), {}
    for i in range(M // W):
        x0 = -1 - (i * W + n) * dx
        a0, a1 = exp_box(x0), exp_box(x0 + n * dx)
        e = binade(a0)
        if binade(a1) != e:
            holes["cross-binade"] += 1
            witnesses.setdefault("cross-binade", f"{BEGIN + i*W:08x}")
            rows.append((0, 0, 0))
            continue
        scale = p2(23 - e)
        a, b = (j * scale for j in a0)
        c, d = (j * scale for j in a1)
        assert d * dx ** 2 < F(2, Q)
        sag = (F(2, Q) - a * dx ** 2) * n * n / 8
        l = (c - b) / n - 1 - F(n, Q)
        h = (d - a) / n - 1 - F(n, Q)
        shift = round(Q * (l + h) / 4)
        root = min(n, max(0, -shift))
        def diff(r):
            return r * (2 * shift + r)
        vmin, vmax = diff(root), max(0, diff(n))
        y0 = round(Q * ((a + b + 1 + sag) / 2))
        n0 = (y0 + vmin) // Q
        N0 = y0 - n0 * Q
        if N0 + vmax >= U:
            holes["lift-range"] += 1
            witnesses.setdefault("lift-range", f"{BEGIN + i*W:08x}")
            rows.append((0, 0, 0))
            continue
        err = sag / 2 + (b - a) / 2 + F(1, 2 * Q)
        err += n * max(abs(F(2 * shift, Q) - l), abs(F(2 * shift, Q) - h))
        assert err < F(1, 4) and 0 <= N0 + vmin < Q
        max_err = max(err, max_err)
        max_width = max(max_width, N0 + vmax)
        bias = ((e + 127) << 23) - M
        assert 0 < bias + n0 < U
        rows.append((bias + n0, shift % U, (N0 - shift * shift) % U))
    receipt = {
        "range": "-2 < x <= -1", "row_original_words": W, "q_fraction_bits": 21,
        "row_bytes": 12, "rows": len(rows), "table_bytes": 12 * len(rows),
        "rows_rejected": dict(holes), "first_row_reject_witness": witnesses,
        "certified_candidate_words": (len(rows) - sum(holes.values())) * W,
        "maximum_unsigned_lift": max_width, "strict_guard_ulp": "1/4",
        "error_ceiling_ulp_1e12": -((-max_err * 10**12) // 1) / 10**12,
    }
    return rows, receipt


def digits():
    ln2 = log_box(F(2))
    cuts, mod31, steps = [0], [0], []
    for i in range(1, 13):
        l, h = (j * i * (1 << 31) for j in ln2)
        a = l // 1
        assert a < l < h < a + 1
        mod31.append(a % U)
        cuts.append(a >> 2)
    assert cuts[11] < U - 1 < cuts.pop()
    cuts += [U - 1] * (16 - len(cuts))
    for i in range(1, 32):
        l, h = (t * (1 << 31) for t in log_box(1 + p2(-i)))
        a = l // 1
        assert a < l < h < a + 1
        steps.append(a + 1)
    assert (ln2[1] * (1 << 31)) < 2 * steps[0]
    assert steps[-1] == 1 and all(2 * b >= a for a, b in zip(steps, steps[1:]))
    return (cuts, mod31, steps), {
        "range": "1/8 <= |x| < 8, both signs", "number_of_digits": 31,
        "table_bytes": 4 * (len(cuts) + len(mod31) + len(steps)),
        "strict_error_Q31_ticks": 126,
        "error_ulp": "126/256, one-sided", "range_cut_precision": "exact comparisons on Q29 inputs",
    }


def emit():
    qs, qr = square()
    ds, dr = digits()
    ret = "/* Analytic constants; prepend to kernel.c for a standalone probe TU. */\n"
    ret += "struct sq_row { uint32_t rank, translate, phase; };\n"
    ret += f"static const struct sq_row sq_rows[{len(qs)}] = {{\n"
    ret += "".join("    {" + ", ".join(f"{x}u" for x in r) + "},\n" for r in qs) + "};\n"
    for name, v in zip(("cuts", "mod31", "log_digit"), ds):
        ret += f"static const uint32_t {name}[{len(v)}] = {{\n"
        ret += "".join("    " + ", ".join(f"{x}u" for x in v[k:k+8]) + ",\n" for k in range(0, len(v), 8))
        ret += "};\n"
    src = ret.encode("ascii") + (HERE / "kernel.c").read_bytes()
    return src, qs, ds, {
        "source_sha256": digest(src), "source_bytes": len(src), "square": qr, "log_digit": dr,
        "exp_enclosure_source_sha256": digest((HERE.parent / "curvature-atlas/screen.py").read_bytes()),
    }


def square_model(w, rows):
    if not BEGIN <= w < BEGIN + M:
        return 0, "scope"
    j = w - BEGIN
    rank, b, phase = rows[j // W]
    if not rank:
        return 0, "row"
    r = W - 1 - (j % W)
    z = ((b + r) ** 2 + phase) % U
    if not Q // 4 <= z % Q < 3 * Q // 4:
        return 0, "rne"
    return rank + r + z // Q, "hit"


def digit_model(w, ds):
    e = ((w >> 23) & 255) - 124
    if not 0 <= e < 6:
        return 0, "scope"
    cuts, mod, steps = ds
    x = ((w & (M - 1)) + M) << (e + 3)
    n = sum(x > c for c in cuts[1:])
    if w >> 31:
        z, k = (mod[n + 1] - 4*x) % U, 126 - n
    else:
        z, k = (4*x - mod[n] - int(n != 0)) % U, 127 + n
    y = 1 << 31
    for i, c in enumerate(steps, 1):
        if z >= c:
            z -= c
            y = y * ((1 << i) + 1) // (1 << i)
    assert z == 0 and 1 << 31 <= y < U
    if (y + 128) % 256 >= 130:
        return 0, "rne"
    return (k - 1) * M + (y + 128) // 256, "hit"


def layout_bound():
    # A relaxation: give the integer carrier, phase, translation, output
    # exponent, and original-word row index free. Only curvature/lift matter.
    output, witnesses = {}, {}

    @lru_cache(maxsize=None)
    def enclosure(x):
        t = exp_box(x)
        return binade(t), t

    @lru_cache(maxsize=None)
    def squared_step(v):
        l, h = exp_box(v)
        return (l - 1) ** 2, (h - 1) ** 2

    for sign in (0, 1):
        for e in range(-3, 3):
            ekey = f"{'-' if sign else '+'}:e={e}"
            dx = p2(e - 23)
            x0 = -p2(e + 1) + dx if sign else p2(e)
            reasons, widths = Counter(), Counter()

            def inspect(i, n):
                x = x0 + i * dx
                h = (n - 1) // 2
                ea, a = enclosure(x)
                eb, _ = enclosure(x + (n - 1) * dx)
                if ea != eb:
                    return "cross-binade", None
                if not h:
                    return None, None  # relaxation: free 1- or 2-point fit
                escale = p2(23 - ea)
                qlo, qhi = squared_step(h * dx)
                klo, khi = a[0] * escale * qlo, a[1] * escale * qhi
                if klo <= 1:
                    return None, None  # permit any affine when not excluded
                s = 2 * h
                _, b = enclosure(x + s * dx)
                s0, s1 = (b[0] - a[1]) * escale / s, (b[1] - a[0]) * escale / s
                integer = -((-s0) // 1)
                dist = 0 if s1 >= integer else min(s0 - (integer - 1), integer - s1)
                cmin, cmax = (klo - 1) / (2*h*h), (khi + 1) / (2*h*h)
                p = p2(log2_floor(cmax))
                vals = [float(v) for v in (s0, s1, klo, khi, cmin, cmax, dist)]
                if p < cmin:
                    return "dyadic-curvature", vals
                if U * p < dist * s - F(1, 2):
                    return "32-bit-lift", vals
                return None, None

            stack = [(0, M)]
            while stack:
                i, n = stack.pop()
                reason, vals = inspect(i, n)
                if reason:
                    assert n >= 2 and n & (n - 1) == 0
                    reasons[reason] += 1
                    if reason not in witnesses and vals:
                        wprefix = (sign << 31) | ((e + 127) << 23)
                        f = M - 1 - i if sign else i
                        witnesses[reason] = {"natural_word_first_in_increasing_x": f"{wprefix+f:08x}",
                                             "n": n, "values": vals}
                    stack.extend(((i + n // 2, n // 2), (i, n // 2)))
                else:
                    widths[n] += 1
            assert sum(n*k for n, k in widths.items()) == M
            output[ekey] = {"forced_splits": dict(reasons), "leaves_lower_bound": sum(widths.values()),
                            "leaves_by_word_width": dict(sorted(widths.items()))}
            enclosure.cache_clear()
    s = sum(v["leaves_lower_bound"] for v in output.values())
    return {"scope": "full opposing signed e=-3..2 coverage with dyadic raw-word rows; arbitrary integer carrier, no per-word high-lift side channel, <=1/4 ULP uniform error",
            "leaves_lower_bound": s, "bytes_if_8_per_literal_leaf": 8*s,
            "bytes_if_12_per_literal_leaf": 12*s, "by_band": output,
            "witness_value_order": ["slope_lo", "slope_hi", "second_diff_lo", "second_diff_hi",
                                    "curvature_lo", "curvature_hi", "distance_to_integer_lo"],
            "first_non_cross_witnesses": witnesses}


if __name__ == "__main__":
    if sys.argv[1:] == ["--bound"]:
        report = layout_bound()
        save(HERE / "bound.json", report)
    else:
        assert not sys.argv[1:]
        src, _, _, report = emit()
        (HERE / "generated.c").write_bytes(src)
        save(HERE / "design.json", report)
    print(json.dumps(report, indent=2))
