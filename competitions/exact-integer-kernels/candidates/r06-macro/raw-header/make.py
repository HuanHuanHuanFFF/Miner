"""Certified output exponents encoded as a carry from raw input words."""

from decimal import Decimal, localcontext
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
LO, HI, W = 0x3d000000, 0x41800000, 1 << 19
MASK, SIGN = (1 << 32) - 1, 1 << 31
N = (HI - LO) // W
FN = ("exp", "sigmoid", "tanh")
assert N == 144


def sha(b):
    return sha256(b).hexdigest()


def p2(i):
    return F(2) ** i


def exp_bounds(x):
    with localcontext() as ctx:
        ctx.prec = 66
        d = (Decimal(x.numerator) / Decimal(x.denominator)).exp()
        return F(d.next_minus()), F(d.next_plus())


def actual_exponent(f, w):
    m = w & 0x7fffffff
    assert LO <= m < HI
    sign = w >> 31
    x = ((1 << 23) | (m & 0x7fffff)) * p2((m >> 23) - 150)
    a, b = exp_bounds(x * (2 if f == "tanh" else 1))
    if f == "exp":
        l, u = (1/b, 1/a) if sign else (a, b)
    elif f == "sigmoid":
        l, u = (1/(1+b), 1/(1+a)) if sign else (a/(1+a), b/(1+b))
    else:
        assert f == "tanh"
        l, u = (a-1)/(a+1), (b-1)/(b+1)
    e = l.numerator.bit_length() - l.denominator.bit_length()
    e -= l < p2(e)
    assert p2(e) <= l < u < p2(e+1), (f, hex(w), e)
    return e


def make_bank(f, sign):
    descending = bool(sign) and f != "tanh"
    xor = MASK if descending else 0
    rows = []
    for j in range(N):
        lo = LO + j*W
        first = (lo + (W - 1 if descending else 0)) | (sign << 31)

        def w_at(r):
            return first - r if descending else first + r

        e, end = (actual_exponent(f, w_at(r)) for r in (0, W-1))
        assert end-e in (0, 1), (f, sign, j, e, end)
        cut = W
        if end != e:
            a, b = 0, W-1
            while b-a > 1:
                mid = (a+b)//2
                if actual_exponent(f, w_at(mid)) == e:
                    a = mid
                else:
                    b = mid
            assert actual_exponent(f, w_at(b-1)) == e
            assert actual_exponent(f, w_at(b)) == e+1
            cut = b
        offset = (((e+126) << 23) - ((first ^ xor) << 4) + ((W-cut) << 4)) & MASK
        tests = {0, W-1}
        if cut < W:
            tests.update((cut-1, cut))
        for r in tests:
            packed = (((w_at(r) ^ xor) << 4) + offset) & 0xff800000
            assert packed == (actual_exponent(f, w_at(r)) + 126) << 23
        rows.append({"word0": f"{first:08x}", "descending": descending, "cut": cut,
                     "start_e": e, "table_word": offset})
    return rows


def generate():
    banks = {
        "exp": make_bank("exp", 0) + make_bank("exp", 1),
        "sigmoid": make_bank("sigmoid", 1),
        "tanh": make_bank("tanh", 0),
    }
    assert all(actual_exponent("sigmoid", w) == -1 for w in (LO, HI-1))
    pieces = []
    for f, rows in banks.items():
        pieces.append(f"static const uint32_t raw_{f}_rows[{len(rows)}] = {{\n")
        for i in range(0, len(rows), 8):
            pieces.append("    " + ", ".join(f"0x{d['table_word']:08x}u" for d in rows[i:i+8]) + ",\n")
        pieces.append("};\n")
    pieces.append("\n" + (HERE / "front.c").read_text(encoding="ascii"))
    src = "".join(pieces).encode("ascii")
    return src, {
        "scope": "output binary32 exponent only; mantissa not computed, no candidate score",
        "domain": "both signs, 2^-5 <= |x| < 16",
        "exponents": "true output magnitude floor(log2), not exponent rounded after a carry",
        "raw_tile_width_words": W, "raw_tiles_per_sign": N,
        "bits_of_tables": sum(len(v)*32 for v in banks.values()),
        "source_sha256": sha(src), "banks": banks,
        "finite_monotone_boundary_assertions": {
            f: sum(r["cut"] < W for r in rows) for f, rows in banks.items()
        },
    }


if __name__ == "__main__":
    import sys
    src, doc = generate()
    Path(sys.argv[1]).write_bytes(src)
    Path(sys.argv[2]).write_bytes((json.dumps(doc, indent=2) + "\n").encode("ascii"))
