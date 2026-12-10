"""Generate a two-low-MUL exp screen, with no scored-input dependency."""

import argparse
from decimal import Decimal, localcontext
from fractions import Fraction
import hashlib
import math
import struct
from pathlib import Path


START = 0xBF800000
SPAN = 1 << 24
CELL_BITS = 14
HALF = 1 << (CELL_BITS - 1)
PARENT_SHA = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"


def x_at(word):
    return -struct.unpack("<f", struct.pack("<I", word))[0]


def interval_exp(word):
    # Converting binary32 to Decimal is exact. Decimal.exp is correctly
    # rounded; the adjacent decimals enclose the exact real result.
    x = Decimal.from_float(x_at(word))
    y = (-x).exp()
    return y.next_minus(), y, y.next_plus()


def balanced_parameters(start, center, e):
    with localcontext() as ctx:
        ctx.prec = 70
        lo, y, hi = interval_exp(center)
        k = math.frexp(float(y))[1] - 1
        low, high = Decimal(2)**k, Decimal(2)**(k + 1)
        if not low <= lo <= hi < high:
            return None
        # Endpoints suffice because exp(-x) decreases.
        if not (interval_exp(start)[2] < high
                and interval_exp(start + 2 * HALF - 1)[0] >= low):
            return None
        scale = Fraction(2) ** (23 - k)
        mlo, mhi = Fraction(lo) * scale, Fraction(hi) * scale
        factor = Fraction(2) ** (e - 23 + 16)
        slope, slope_hi = math.floor(mlo * factor), math.floor(mhi * factor)
        assert slope == slope_hi
        up = math.ceil(mlo)
        assert up == math.ceil(mhi)
        phase = round((up - mhi) * (1 << 14))
        assert phase == round((up - mlo) * (1 << 14))
        return k, up, slope, phase


def make_row(start, balanced):
    center = start + HALF
    e = (center >> 23) - 383  # exponent of |x| for negative input word
    assert e in (0, 1)
    if balanced:
        coefficients = balanced_parameters(start, center, e)
        if coefficients is None:
            return 0, 8192
        k, up, slope, phase = coefficients
    else:
        y = math.exp(-x_at(center))
        _, output_e = math.frexp(y)
        k = output_e - 1
        if any(
            math.frexp(math.exp(-x_at(w)))[1] != output_e
            for w in (start, start + 2 * HALF - 1)
        ):
            return 0, 8192  # zero slope, exactly on the guard boundary
        mantissa = math.ldexp(y, 23 - k)
        up = math.ceil(mantissa)
        slope = round(math.ldexp(mantissa, e - 23 + 16))
        phase = round((up - mantissa) * (1 << 14))
    word = ((k + 126) << 23) + up
    if phase == 1 << 14:
        word -= 1
        phase = 0
    assert 0 < slope < 1 << 18 and 0 <= phase < 1 << 14
    # A conservative bound, independent of floating point, on C's signed work.
    lo, hi = -slope * HALF, slope * (HALF - 1)
    s = 24 - e
    quadratic_cap = max(abs(lo >> s), abs(hi >> s)) * HALF
    bias = 4 * phase + 32768
    if lo < -(1 << 31) or hi >= 1 << 31:
        return 0, 8192
    if lo - quadratic_cap < -(1 << 31) or hi + bias >= 1 << 31:
        return 0, 8192
    return word, (slope << 14) | phase


def generate(guard, balanced):
    assert 1 <= guard <= 32767
    if balanced:
        a = Fraction(1, 512)
        # Combined slope quantization and staged floor, then phase and
        # Taylor errors. a bounds |h*t|; exp(a) <= 1/(1-a).
        bound = Fraction(1, 8) * (1 + a/2) + Fraction(1, 1 << 15)
        bound += (1 << 24) * a**3 / ((1-a) * 6)
        print(f"analytic error ceiling: {float(bound):.9f} ulp; guard: {guard/65536:.9f}")
        assert bound < Fraction(guard, 65536)
    rows = [make_row(start, balanced) for start in range(START, START + SPAN, 2 * HALF)]
    table = "\n".join(f"    {{0x{b:08x}u, 0x{p:08x}u}}," for b, p in rows)
    print(f"{len(rows)} rows, {sum(b == 0 for b, _ in rows)} defer rows, {8 * len(rows)} bytes")
    return (
        f"#define EIK_R04_EXP_GUARD {guard}u\n"
        "static const struct eik_r04_exp_row { uint32_t upper, packed; } "
        f"eik_r04_exp_rows[{len(rows)}] = {{\n{table}\n}};\n"
        + Path(__file__).with_name("quad.c.inc").read_text(encoding="ascii")
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("destination", type=Path)
    ap.add_argument("--guard", type=int, default=10000)
    ap.add_argument("--balanced", action="store_true")
    ap.add_argument("--parent", type=Path)
    args = ap.parse_args()
    source = generate(args.guard, args.balanced)
    if args.parent is not None:
        parent = args.parent.read_bytes()
        assert hashlib.sha256(parent).hexdigest() == PARENT_SHA
        text = parent.decode("ascii").replace("\r\n", "\n")
        anchor = "uint32_t eik_exp(uint32_t w)\n{\n"
        assert text.count(anchor) == 1
        source = text.replace(
            anchor,
            source + "\n" + anchor + "    uint32_t fast = eik_r04_quad_exp(w);\n"
            "    if (fast != 0) return fast;\n",
        )
    data = source.encode("ascii")
    assert len(data) <= 262144
    args.destination.write_bytes(data)
    print(f"{len(data)} bytes, SHA-256 {hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
