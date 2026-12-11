"""Certified phase coefficients for a shared raw-word exp rank."""

from decimal import Decimal, localcontext
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
LO, HI, SIGN = 0x3d000000, 0x41000000, 1 << 31
Q, B = 1 << 28, 1 << 20
C, K = 0x71547652, 45426


def sha(data):
    return sha256(data).hexdigest()


def ln_two():
    n, t, x = 36, F(1,3), F(0)
    for i in range(n):
        x += 2*t/(2*i+1)
        t /= 9
    return x, x + 2*t/((2*n+1)*F(8,9))


def floor(x):
    return x.numerator // x.denominator


def exp_directed(x, up):
    assert x.denominator & (x.denominator-1) == 0
    with localcontext() as ctx:
        ctx.prec = 130
        d = Decimal(x.numerator)/Decimal(x.denominator)
        assert F(d) == x
        r = d.exp()
        return F(r.next_plus() if up else r.next_minus())


def generate():
    lnlo, lnhi = ln_two()
    assert C == floor((1/lnhi-1)*(1<<32)) == floor((1/lnlo-1)*(1<<32))
    assert K == floor(lnhi*(1<<16)) == floor(lnlo*(1<<16))
    h = floor(lnlo * (1<<96))
    assert h == floor(lnhi*(1<<96))
    dy0, dy1 = F(h,1<<96), F(h+1,1<<96)
    rows = []
    for j in range(256):
        el, eu = (exp_directed(dy0*j/256, False), exp_directed(dy1*j/256, True)) if j else (F(1),F(1))
        a, s = floor((el-1)*Q), floor(el*lnlo*B)
        assert a == floor((eu-1)*Q) and s == floor(eu*lnhi*B)
        rows.append((a,s))

    # x is exactly Q28. Both signed phase estimates are lower by <2 ticks.
    # H'(s) <= 2 ln 2 even when the interval straddles an output binade.
    coord_err = 4*lnhi
    r_max = B-1
    # All pieces of the prewarp are floored using positive integers.
    warp_err = (2*r_max*31*lnhi/(1<<29) + lnhi/32 + 1
                + (lnhi-F(K,1<<16))*F(r_max*r_max,1<<29))
    t = lnhi/256
    tail_err = 2*Q*t**3/(6*(1-t/4))
    dmax = r_max + floor(lnhi*F(r_max*r_max,1<<29))
    smax = max(s for _,s in rows)
    assert ((r_max>>5)**2>>14)*K < 1 << 32
    assert smax*1023 < 1<<32
    assert smax*(dmax>>10) + ((smax*1023)>>10) < 1<<32
    # Anchor floor, slope floor, exact-split-product floor, prewarp, Taylor, coordinate.
    total = 1 + F(dmax,B) + 1 + 2*lnhi*warp_err + tail_err + coord_err
    assert total < 10
    # When unwrapping the 16-binade modular coordinate, even the lower
    # estimate plus a rounding bias is strictly on its original side of zero.
    assert F(8,1)/lnlo < 12
    assert Q//32 - 2 > 16
    # H is continuous, H(0)=0, slope >= ln 2. At the minimum |x|, |Q*H|>=Q/32.
    assert Q//32 > 10+16
    body = ("struct cr_row { uint32_t anchor, slope; };\n"
            "static const struct cr_row cr_rows[256] = {\n"
            + "".join(f"    {{ {a}u, {s}u }},\n" for a,s in rows)
            + "};\n" + (HERE/"core.c").read_text(encoding="ascii")).encode("ascii")
    report = {
        "domain": "both signs, 2^-5 <= abs(x) < 8",
        "analytic_interval": "exact rational ln2; 96-bit dyadic exp inputs with directed Decimal neighbours",
        "table_bytes": 8*len(rows),
        "coefficient_bound_fractions": {
            name: str(x) for name,x in (("coordinate",coord_err),("prewarp",warp_err),
                                       ("exp_remainder",tail_err),("whole",total))
        },
        "strict_absolute_error_rank_ticks": float(total),
        "strict_absolute_error_ulps": float(total/32),
        "max_warped_integer": dmax,
        "max_slope": smax,
        "source_sha256": sha(body),
    }
    return rows, body, report


if __name__ == "__main__":
    _, c, r = generate()
    (HERE/"synth.json").write_bytes((json.dumps(r,indent=2)+"\n").encode("ascii"))
    (HERE/"generated.c").write_bytes(c)
