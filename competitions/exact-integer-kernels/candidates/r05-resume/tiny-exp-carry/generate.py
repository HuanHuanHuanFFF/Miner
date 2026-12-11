"""Generate a one-carry exact exp lattice for a contiguous tiny argument range."""

import argparse
from decimal import Decimal, localcontext
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LO = 0x33000000
HI = 0x36800000
SHIFT = 18
UNIT = 1 << SHIFT
N = HI-LO
OUT = 0xffffffff


def decode(u):
    if 0 <= u < N:
        return (HI-1-u) | 0x80000000
    assert N <= u < 2*N
    return LO+(u-N)


def rounded(w):
    e = ((w>>23)&255)-127
    m = (w&0x7fffff)|0x800000
    x = Decimal(-m if w>>31 else m)/(1<<(23-e))
    f = x.exp()
    units = 1 << (24 if w>>31 else 23)
    a, b = (F(1,2)+(F(p)-1)*units for p in (f.next_minus(),f.next_plus()))
    assert a//1 == b//1, hex(w)
    return 0x3f800000 + a//1


def make_rows():
    rows = []
    transitions = []
    with localcontext(prec=71):
        out_base = rounded(decode(0))
        for u in range(0,2*N,UNIT):
            start, end = u, u+UNIT-1
            y, z = rounded(decode(start)), rounded(decode(end))
            assert 0 <= z-y <= 1
            if y == z:
                p0 = (y-out_base)*UNIT
            else:
                left, right = start, end
                while right-left > 1:
                    i = (left+right)//2
                    if rounded(decode(i)) == y:
                        left = i
                    else:
                        right = i
                assert rounded(decode(right-1)) == y and rounded(decode(right)) == z
                p0 = (y-out_base+1)*UNIT-(right-start)
                transitions.append(dict(u=right,below=decode(right-1),at=decode(right),a=y,b=z))
            assert 0 <= p0 <= p0+UNIT-1 < 1<<32
            rows.append((p0-u)&0xffffffff)
        assert rounded(decode(N-1))==rounded(decode(N))==0x3f800000
        assert (LO % UNIT) == (HI % UNIT) == 0 and len(rows)==2*N//UNIT
    return out_base,rows,transitions


def source(out_base,rows):
    head = (f"#define EXP_ABS_FIRST 0x{LO:08x}u\n#define EXP_SPAN 0x{N:08x}u\n"
            f"#define EXP_SHIFT {SHIFT}u\n#define EXP_OUT_BASE 0x{out_base:08x}u\n"
            f"#define EXP_OUTSIDE 0x{OUT:08x}u\n"
            f"static const uint32_t exp_rows[{len(rows)}]={{\n")
    body = "".join(",".join(f"0x{x:08x}u" for x in rows[i:i+10])+",\n"
                   for i in range(0,len(rows),10))
    return (head+body+"};\n"+(HERE/"kernel.c.inc").read_text(encoding="ascii")
            +"\nuint32_t eik_exp(uint32_t w) { return tiny_exp_carry(w); }\n").encode("ascii")


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("out",type=Path)
    ap.add_argument("receipt",type=Path)
    args=ap.parse_args()
    b,r,t=make_rows()
    c=source(b,r)
    args.out.write_bytes(c)
    args.receipt.write_text(json.dumps(dict(
        scope="exp threshold carry, complete on both sign intervals only",
        abs_first=LO,abs_limit=HI,shift=SHIFT,out_base=b,
        rows=len(r),table_bytes=4*len(r),words=2*N,
        src_sha256=hashlib.sha256(c).hexdigest(), transitions=t,
    ),indent=2)+"\n",encoding="ascii",newline="\n")


if __name__=="__main__":
    main()
