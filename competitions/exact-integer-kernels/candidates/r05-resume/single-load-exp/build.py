"""One data load, one low-word multiply, certified guarded exp[-2,-1]."""

import argparse
from decimal import Decimal, localcontext
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path


HERE = Path(__file__).resolve().parent
PARENT_SHA = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
Q = 1 << 20
H = 1 << 23
F = 32
WRAP = 1 << 32
FIRST_MINUS_BIAS = 0x3E000000 - 2048
GUARD = 15 * (Q // 128)


def exp_interval(u):
    # x=-(1+u/2^23) exactly; correctly rounded exp is enclosed by its
    # immediate neighbors. The Decimal path only runs offline.
    x = -Decimal(H + u) / H
    p = x.exp()
    return Fraction(p.next_minus()), Fraction(p.next_plus())


def synthesize(center, half, center_curve):
    yl, yh = exp_interval(center)
    k = -2 if yl >= Fraction(1, 4) else -3
    edge_low, edge_high = Fraction(2)**k, Fraction(2)**(k+1)
    # An output exponent change inside the cell can change the ULP.
    if exp_interval(center - half)[1] >= edge_high:
        return 0, "binade", None, 0
    if exp_interval(center + half - 1)[0] < edge_low:
        return 0, "binade", None, 0
    scale = 1 << (23 - k)
    ml, mh = yl * scale, yh * scale
    ideal = (ml + mh) / 512
    curvature = mh * Fraction(half, H)**2 / (2 * (1 - Fraction(half, H)))
    best = None
    for s in range(max(32768, round(ideal)-3), min(65535, round(ideal)+3) + 1):
        meta = (s - 32768) | ((k + 3) << 15)
        base = FIRST_MINUS_BIAS + (meta << 8)
        # The base's high bits incorporate the output exponent; this stores
        # no separate base word. Search the lower 16 bits against the full
        # intercept, not just phase modulo Q.
        assert (k + 126)*(1 << 23) + s*256 - 2048 == base
        zl, zh = (ml - s*256 + Fraction(4097, 2))*Q, (mh - s*256 + Fraction(4097, 2))*Q
        target = (zl + zh)/2 + (curvature*Q/2 if center_curve else 0)
        intercept_origin = (s*((meta << 16) - (center << 5))) % WRAP
        slope_error = half * max(abs(Fraction(s*F, Q) - m/H) for m in (ml, mh))
        for wrap in (-1, 0, 1):
            low = round((target - intercept_origin + wrap*WRAP) / s)
            if not 0 <= low <= 65535:
                continue
            p0 = (intercept_origin + s*low) % WRAP
            # Although the raw unsigned product wraps, the centered form is
            # proven not to: no hidden change of branch or output offset.
            if p0 - s*F*(half-1) < 0 or p0 + s*F*half >= WRAP:
                continue
            if center_curve:
                # exp is convex, so the remainder from the center tangent is
                # one-sided in [0,curvature]. Use this to center the fitted
                # intercept, without changing the C arithmetic.
                elo = (p0 - zh)/Q - slope_error - curvature
                ehi = (p0 - zl)/Q + slope_error
                error = max(abs(elo), abs(ehi))
            else:
                error = max(abs(p0-z) for z in (zl, zh))/Q + slope_error + curvature
            value = (meta << 16) | low
            if value and error < Fraction(GUARD, Q) and (best is None or error < best[0]):
                best = error, value, s, p0, zl, zh
    if best is None:
        return 0, "no_fit", None, 0
    error, value, s, p0, zl, zh = best
    assert value != 0
    correction = 0
    if center_curve and half == 1024:
        intercept = round((zl-p0)/1024)
        slope = round(Q*ml/H-s*F)
        assert intercept == round((zh-p0)/1024)
        assert slope == round(Q*mh/H-s*F)
        assert abs(s*256-ml) <= 896 and abs(s*256-mh) <= 896
        # Bound every signed correction intermediate and prove that
        # corrected p stays in the same unsigned coordinate window.
        extra_q = (half*half*s + (1 << 19)-1) >> 19
        magnitude = abs(intercept)*1024 + abs(slope)*half + extra_q
        if (-128 <= intercept <= 127 and -128 <= slope <= 127
                and p0 - s*F*(half-1) >= magnitude
                and p0 + s*F*half + magnitude < WRAP):
            correction = ((slope+128) << 8) | (intercept+128)
    return value, "fit", error, correction


def generate(bits, center_curve, refine):
    # bits is the raw residual width, not the index width.
    assert bits in (10, 11)
    width = 1 << bits
    with localcontext() as ctx:
        ctx.prec = 70
        rows = [synthesize(n + width//2, width//2, center_curve) for n in range(0, H, width)]
    vals = [row[0] for row in rows]
    errors = [x[2] for x in rows if x[2] is not None]
    table = "\n".join(
        ",".join(f"0x{v:08x}u" for v in vals[i:i+12]) + ","
        for i in range(0, len(vals), 12)
    )
    block = (
        f"#define EIK_R05_ONE_LOAD_SHIFT {bits}u\n"
        f"#define EIK_R05_ONE_LOAD_GUARD {GUARD}u\n"
        f"static const uint32_t eik_r05_one_load_data[{len(vals)}]={{\n{table}\n}};\n"
    )
    refine_bound = None
    if refine:
        assert bits == 11 and center_curve
        a = Fraction(1024, H)
        remainder = (1 << 24)*Q*a**3/(6*(1-a))
        approx_errors = 512 + 512 + 7 + 3    # intercept, slope, M and shifts
        refine_bound = approx_errors + remainder
        assert refine_bound < 1100
        delta = [r[3] for r in rows]
        correction_table = "\n".join(
            ",".join(f"0x{z:04x}u" for z in delta[i:i+16]) + ","
            for i in range(0, len(delta), 16)
        )
        block += f"static const uint16_t eik_r05_refine_data[{len(delta)}]={{\n{correction_table}\n}};\n"
    block += (HERE / ("refine.c.inc" if refine else "kernel.c.inc")).read_text(encoding="ascii")
    info = {
        "cell_bits": bits, "cell_count": len(vals), "table_bytes": 4*len(vals),
        "fitted_rows": len(errors),
        "binade_defer_rows": sum(row[1] == "binade" for row in rows),
        "fit_defer_rows": sum(row[1] == "no_fit" for row in rows),
        "analytic_error_bound_ulp": max(map(float, errors)),
        "guard_ulp": GUARD/Q, "center_curve": center_curve, "seed": None,
    }
    if refine:
        info.update(correction_table_bytes=2*len(rows), correction_rows=sum(d != 0 for d in delta),
                    refinement_guard_q_units=1100, refinement_analytic_bound_q_units=float(refine_bound))
    return block, info


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("receipt", type=Path)
    parser.add_argument("--bits", type=int, default=10)
    parser.add_argument("--center-curve", action="store_true")
    parser.add_argument("--refine", action="store_true")
    parser.add_argument("--parent", type=Path)
    args = parser.parse_args()
    text, info = generate(args.bits, args.center_curve, args.refine)
    if args.parent is not None:
        raw = args.parent.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == PARENT_SHA
        parent = raw.decode("ascii").replace("\r\n", "\n")
        assert "\\\n" not in parent   # safe line indentation trim
        new = "\n".join(line.lstrip(" \t") for line in parent.split("\n"))
        at = "uint32_t eik_exp(uint32_t w)\n{\n"
        assert new.count(at) == 1
        text = new.replace(at, text + "\n" + at
                           + "uint32_t fast=eik_r05_one_load_exp(w);\nif(fast)return fast;\n")
    raw = text.encode("ascii")
    assert len(raw) <= 262144, len(raw)
    info.update(source_bytes=len(raw), source_sha256=hashlib.sha256(raw).hexdigest(),
                parent_sha256=PARENT_SHA if args.parent else None)
    args.out.write_bytes(raw)
    output = json.dumps(info, indent=2) + "\n"
    args.receipt.write_text(output, encoding="ascii", newline="\n")
    print(output, end="")


if __name__ == "__main__":
    main()
