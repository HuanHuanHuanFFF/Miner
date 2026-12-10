"""Build a shared two-MUL core for a central tanh / positive-sigmoid domain."""

import argparse
from decimal import Decimal, localcontext
from fractions import Fraction
import hashlib
import math
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
START, STOP = 0x3F900000, 0x41000000
WIDTH = 1 << 14
HALF = WIDTH // 2
Q = 1 << 18
R = 1 << 19
GUARD = 10500
PARENT_SHA = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"


def sigmoid_interval(w):
    y = Decimal.from_float(struct.unpack("<f", struct.pack("<I", w))[0])
    neg = (-y).exp()  # correctly rounded at the caller's decimal precision
    return (
        1 / (1 + Fraction(neg.next_plus())),
        1 / (1 + Fraction(neg.next_minus())),
    )


def stable(f, bounds):
    lo, hi = map(f, bounds)
    assert lo == hi
    return lo


def row(start):
    e = (start >> 23) - 127
    h = Fraction(2) ** (e - 23)
    t = Fraction(HALF) * h
    glo, ghi = sigmoid_interval(start + HALF)
    ylo, _ = sigmoid_interval(start)
    assert ylo > Fraction(3, 4)  # all tanh results are in the [1/2,1) binade
    v = tuple((g - Fraction(1, 2)) * (1 << 25) for g in (glo, ghi))
    base = stable(math.floor, v)
    phase = stable(round, tuple((w - base) * 256 for w in v))
    if phase == 256:
        base, phase = base + 1, 0
    # d(g)=g(1-g) decreases on this region, -g''=d(g)*(2g-1).
    dlo, dhi = ghi * (1 - ghi), glo * (1 - glo)
    s = stable(math.floor, tuple(z * (1 << 25) * h * Q for z in (dlo, dhi)))
    k = stable(round, tuple(
        z * (2 * g - 1) * (1 << 24) * h**2 * Q * R
        for z, g in ((dlo, glo), (dhi, ghi))
    ))
    # g'''=g'(1-6g+6g^2); the second factor is bounded by 1, g' decreases.
    error = Fraction(HALF, Q) + Fraction(HALF**2, 2 * Q * R) + Fraction(1, 512)
    error += (1 << 25) * ylo * (1 - ylo) * t**3 / 6
    assert error < Fraction(GUARD, Q)
    assert 0 < base < 1 << 24 and 0 <= phase < 256
    assert 0 <= s < 1 << 18 and 0 <= k < 1 << 14
    p_bound = HALF * s
    q_bound = HALF * ((HALF * k + R - 1) // R)
    # Includes the largest center phase and both modes' midpoint offsets.
    assert p_bound + q_bound + 3 * Q < 1 << 31
    return (base << 8) | phase, (s << 14) | k, error


def generate():
    with localcontext() as ctx:
        ctx.prec = 70
        rows = [row(x) for x in range(START, STOP, WIDTH)]
    table = "\n".join(f"    {{0x{a:08x}u, 0x{b:08x}u}}," for a, b, _ in rows)
    error = max(e for _, _, e in rows)
    print(f"{len(rows)} rows, {8 * len(rows)} table bytes, "
          f"error ceiling {float(error):.9f} V units, guard {GUARD/Q:.9f}")
    return (
        f"#define EIK_R04_LOGISTIC_GUARD {GUARD}u\n"
        "static const struct eik_r04_logistic_row { uint32_t base_phase, slope_curve; } "
        f"eik_r04_logistic_rows[{len(rows)}] = {{\n{table}\n}};\n"
        + (HERE / "logistic.c.inc").read_text(encoding="ascii")
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("destination", type=Path)
    ap.add_argument("--parent", type=Path)
    args = ap.parse_args()
    output = generate()
    if args.parent is not None:
        parent = args.parent.read_bytes()
        assert hashlib.sha256(parent).hexdigest() == PARENT_SHA
        text = parent.decode("ascii").replace("\r\n", "\n")
        for fn in ("sigmoid", "tanh"):
            anchor = f"uint32_t eik_{fn}(uint32_t w)\n{{\n"
            assert text.count(anchor) == 1
            replacement = (output + "\n" if fn == "sigmoid" else "") + anchor
            replacement += f"    uint32_t fast = eik_r04_{fn}_fast(w);\n"
            replacement += "    if (fast != 0) return fast;\n"
            text = text.replace(anchor, replacement)
        output = text
    data = output.encode("ascii")
    assert len(data) <= 262144
    args.destination.write_bytes(data)
    print(f"{len(data)} source bytes, SHA-256 {hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
