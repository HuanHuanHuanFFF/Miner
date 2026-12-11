"""Prove and generate the exact low-argument tanh rank table."""

import argparse
from decimal import Decimal, localcontext
from fractions import Fraction as F
import hashlib
import json
import math
from pathlib import Path


HERE = Path(__file__).resolve().parent
PARENT_SHA = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
N = 1 << 23
FIRST_EXP, LAST_EXP = -12, -8


def bounds(e, i):
    # Input is x=(N+i)*2^(e-23). Decimal representation and 2*x
    # are exact at this precision. Bound the one exponential outwards.
    x = Decimal(N+i) / (1 << (23-e))
    p = (-2*x).exp()
    pl, ph = map(F, (p.next_minus(), p.next_plus()))
    ymin, ymax = (1-ph)/(1+ph), (1-pl)/(1+pl)
    return (F(x)-ymax)*(1 << (23-e)), (F(x)-ymin)*(1 << (23-e))


def fixed_round(interval, factor=1):
    z = [math.floor(x*factor + F(1, 2)) for x in interval]
    assert z[0] == z[1], interval
    return z[0]


def make_rows(fixed):
    table = [0] * (2560 if fixed else 1024)
    summaries = []
    for e in range(FIRST_EXP, LAST_EXP+1):
        b = 14 if fixed else -2*e-2
        width = 1 << b
        assert F(width, 1 << (-2*e-2)) <= 1  # range of d in one cell < 1
        rows = N//width
        imax = 0
        nsteps = 0
        for j in range(rows):
            i = j*width
            a = fixed_round(bounds(e, i))
            z = fixed_round(bounds(e, i+width-1))
            assert a <= z <= a+1
            if a == z:
                threshold = width
            else:
                low, high = i, i+width-1
                while high-low > 1:
                    mid = (low+high)//2
                    if fixed_round(bounds(e, mid)) == a:
                        low = mid
                    else:
                        high = mid
                threshold = high-i
                nsteps += 1
            # Around input minimum 2**e, correctly rounded output can
            # start in the previous binade at half spacing. Encode that
            # correction only in the first cell.
            low_correction = 0
            if j == 0:
                low_correction = fixed_round(bounds(e, 0), 2)
                first_high = (low_correction+1)//2
                assert bounds(e, first_high)[1] < first_high+F(1, 4)
                if first_high > 0:
                    assert fixed_round(bounds(e, first_high-1), 2) == low_correction
            assert 0 <= a <= (0xffffff >> (b+1)) and low_correction < 256
            entry = (low_correction << 24) | (a << (b+1)) | threshold
            ix = (e-FIRST_EXP)*rows+j if fixed else rows+j
            assert table[ix] == 0
            table[ix] = entry
            imax = max(imax, z)
        summaries.append(dict(exponent=e, cell_bits=b, rows=rows,
                              cells_with_midpoint=nsteps, max_decrement=imax))
    return table, summaries


def replace_once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def generate(fixed):
    with localcontext() as ctx:
        ctx.prec = 70
        table, summary = make_rows(fixed)
    lines = "\n".join(
        ",".join(f"0x{d:08x}u" for d in table[i:i+12]) + ","
        for i in range(0, len(table), 12)
    )
    code = (
        f"#define EIK_R05_WR_FIXED {int(fixed)}\n"
        f"static const uint32_t eik_r05_wr_table[{len(table)}]={{\n{lines}\n}};\n"
        + (HERE/"kernel.c.inc").read_text(encoding="ascii")
    )
    return code, {"uniform_cell": fixed, "table_bytes": len(table)*4, "per_exponent": summary}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("out", type=Path)
    ap.add_argument("receipt", type=Path)
    ap.add_argument("--fixed", action="store_true")
    ap.add_argument("--parent", type=Path)
    args = ap.parse_args()
    code, receipt = generate(args.fixed)
    if args.parent is not None:
        raw = args.parent.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == PARENT_SHA
        parent = raw.decode("ascii").replace("\r\n", "\n")
        marker = "inline static uint32_t eik_tanh_r(uint32_t w)\n"
        index = parent.index(marker)
        parent = parent[:index] + code + "\n" + parent[index:]
        before = (
            "    if (t < 0x73713000u)\n    {\n      return w;\n    }\n"
            "    if (t <= 0x7627F000u)\n"
        )
        parent = replace_once(parent, before, before[:-len("    if (t <= 0x7627F000u)\n")]
                              + "    if (t < 0x78000000u) return eik_r05_wide_rank(w,t>>24);\n"
                              + "    if (t <= 0x7627F000u)\n")
        before = "  t_l145631:\n  if (new_var18 < 115)\n  {\n    return t_w;\n  }\n"
        parent = replace_once(parent, before, before
                              + "  if (new_var18 < 120) return eik_r05_wide_rank(t_w,new_var18);\n")
        code = parent
    raw = code.encode("ascii")
    assert len(raw) <= 262144
    args.out.write_bytes(raw)
    receipt.update(source_bytes=len(raw), source_sha256=hashlib.sha256(raw).hexdigest(), seed=None)
    data = json.dumps(receipt, indent=2) + "\n"
    args.receipt.write_text(data, encoding="ascii", newline="\n")
    print(data, end="")


if __name__ == "__main__":
    main()
