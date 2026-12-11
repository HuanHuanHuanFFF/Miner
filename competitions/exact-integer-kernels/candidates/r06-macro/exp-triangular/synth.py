"""Generate exact anchor floors and a strict one-sided error bound."""

from decimal import Decimal, localcontext
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
Q = 1 << 7
H = 1 << 23
ROW_WORDS = 2048


def p2(e):
    return Fraction(2) ** e


def floor(a):
    return a.numerator // a.denominator


def interval(x):
    with localcontext() as ctx:
        ctx.prec = 76
        exp = (Decimal(x.numerator) / Decimal(x.denominator)).exp()
        return Fraction(exp.next_minus()), Fraction(exp.next_plus())


def anchors():
    rows = []
    for i in range(ROW_WORDS):
        x = Fraction(i - 1024, 128)
        # The negative last tile starts exactly at -1/2, which is in scope.
        if -Fraction(1, 2) < x < Fraction(1, 2):
            rows.append((0, 0))
            continue
        low, high = interval(x)
        e = low.numerator.bit_length() - low.denominator.bit_length()
        if low < p2(e):
            e -= 1
        assert p2(e) <= low < high < p2(e + 1)
        lo, hi = (v * p2(30 - e) for v in (low, high))
        a = floor(lo)
        assert a < lo < hi < a + 1
        assert H * Q <= a < 2 * H * Q
        rows.append((((e + 127) << 23) + (a // Q - H), a % Q))
    return rows


def cubic():
    return [(i << 10) ** 3 // (6 << 41) for i in range(128)]


def bound():
    # Q31 error: rounded-down second order term (4), sampled and floored cubic
    # term (5), and the positive Taylor remainder (geometric bound).
    residual = 9 + (2**31 * Fraction(1, 128)**4 / 24) / (1 - Fraction(1, 640))
    # Q7 error: anchor floor, anchor truncation in the product, residual,
    # dropped low-low and rounding of the cross part. Each bound is strict.
    return 1 + Fraction(128, 127) + residual + 2


def source(rows, cub):
    return (
        "struct exp_triangle_row { uint32_t word, phase; };\n"
        f"static const struct exp_triangle_row exp_triangle_rows[{len(rows)}] = {{\n"
        + "".join(f"    {{ 0x{w:08x}u, {phase}u }},\n" for w, phase in rows)
        + "};\nstatic const uint8_t exp_triangle_cubic[128] = {\n"
        + "".join("    " + ", ".join(map(str, cub[i:i + 16])) + ",\n" for i in range(0, 128, 16))
        + "};\n\n"
        + (HERE / "probe.c").read_text(encoding="ascii")
    )


def generate(out):
    rows, cub = anchors(), cubic()
    error = bound()
    assert error < 14
    # Loose unsigned intermediate bounds, also hold for a tile crossing a binade.
    assert max(cub) < 256
    tmax = (0x1ffff << 7) + ((0x1ffff >> 2)**2 >> 14) + max(cub)
    assert tmax < 1 << 25
    assert (4095 * 4095 + 4095 * (tmax >> 12)) < 1 << 32
    assert 128 + 64 + (0xffffff * tmax >> 24) < 1 << 31
    c = source(rows, cub).encode("ascii")
    out.write_bytes(c)
    return {
        "source_sha256": sha256(c).hexdigest(),
        "uncompiled_source_bytes": len(c),
        "tables_bytes": len(rows) * 8 + len(cub),
        "active_rows": sum(bool(w) for w, _ in rows),
        "strict_q7_error": str(error),
        "strict_error_ulp_in_anchor_binade": float(error / Q),
        "guard_ticks": 14,
        "domain": "both signs, 0.5 <= |x| < 8",
    }


if __name__ == "__main__":
    import sys
    print(json.dumps(generate(Path(sys.argv[1])), indent=2))
