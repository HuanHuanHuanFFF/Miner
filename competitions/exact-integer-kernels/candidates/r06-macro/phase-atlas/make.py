"""Construct the same normalized high-digit log atlas for eight input exponents."""

from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
LO, HI, SIGN, Q = 0x3d000000, 0x41000000, 1 << 31, 1 << 28
SHIFT = 14
R = (1 << SHIFT) - 1


def sha(data):
    return sha256(data).hexdigest()


def ln2():
    r, a = F(1, 3), F(0)
    for i in range(42):
        a += 2*r/(2*i+1)
        r /= 9
    return a, a + 2*r/(85*F(8,9))


def floor(q):
    return q.numerator // q.denominator


def generate():
    x,y = ln2()
    amin,amax = F(128,y), F(128,x)
    assert 184 < amin < amax < 185
    assert floor((amin-184)*65536) == floor((amax-184)*65536) == 43579
    assert floor((1/y-1)*(1<<32)) == floor((1/x-1)*(1<<32)) == 0x71547652
    words = []
    for j in range(512):
        m = (1<<23) + (j<<SHIFT)
        w=floor(m*amin)
        assert w==floor(m*amax)
        words.append(w)
    assert R*43579<1<<32 and R*184<1<<32 and (1<<24)*amax<1<<32
    assert (1<<23)*amin/128 > 4
    strict = 2+R*(amax-184-F(43579,65536))
    assert strict < F(9,4)
    c = "static const uint32_t atlas_base[512] = {\n"
    for i in range(0,len(words),8):
        c += "    " + ", ".join(f"{v}u" for v in words[i:i+8]) + ",\n"
    c += "};\n" + (HERE/"front.c").read_text(encoding="ascii")
    b=c.encode("ascii")
    return words,b,{
        "domain":"both signs, 2^-5 <= |x| < 8",
        "contract":"Q28 signed lower phase modulo 2^32; abs chart uses input sign to unwrap; 0 outside",
        "positive_pre_shift_error_upper_rational":str(strict),
        "positive_pre_shift_error_upper_ticks":float(strict),
        "positive_post_shift_error_strictly_below":2.25,
        "negative_error_at_most":3,
        "table_bytes":len(words)*4,
        "source_sha256":sha(b),
    }


if __name__=="__main__":
    _,c,t=generate()
    (HERE/"generated.c").write_bytes(c)
    (HERE/"make.json").write_bytes((json.dumps(t,indent=2)+"\n").encode("ascii"))
