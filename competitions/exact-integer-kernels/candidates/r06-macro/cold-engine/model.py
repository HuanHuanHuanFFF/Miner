"""Radix-64 product + replay of dropped columns. No fit, no search."""
import ctypes as ct
from contextlib import contextmanager
from decimal import Decimal, localcontext
from fractions import Fraction as F
from hashlib import sha256
import os
from pathlib import Path
import struct
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
KIT = HERE.parents[4] / ".runtime/eik-r01"
REF = {"template.c": "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df",
       "eik.h": "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"}
NAMES = ("exp", "sigmoid", "tanh")
SIGN, ONE, INF = 1 << 31, 0x3f800000, 0x7f800000
U, V, P = 1 << 32, 1 << 28, 1 << 60
LO = (102 << 23, 103 << 23, 115 << 23)
HI = (134 << 23, 134 << 23, 133 << 23)


def sha(p):
    return sha256(p.read_bytes()).hexdigest()


def enclosure(z):
    # Decimal.exp is correctly rounded; z is exactly representable here.
    with localcontext() as c:
        c.prec = 100
        t = Decimal(-z.numerator) / Decimal(z.denominator)
        assert F(t) == -z
        y = t.exp()
        return F(y.next_minus()), F(y.next_plus())


def make_bank():
    entries, shifts = [], []
    for j in range(448):
        k, b = (j, 0) if j < 128 else (j % 64, j // 64 - 1)
        l, h = enclosure(F(k, 1 << (6*b)))
        e = 0
        if b == 0:
            while h*(1 << e) < F(1, 2):
                e += 1
            assert 0 <= e < 256 and l*(1 << e) > F(1, 2)
            shifts.append(e)
        if k:
            v, w = (x * (P << e) for x in (l, h))
            assert int(v) == int(w) and 0 < v < w < P
            entries.append(int(v))
        else:
            entries.append(P-1)
    assert len(shifts) == 128
    return [v >> 28 for v in entries], [v & (V-1) for v in entries], shifts


def route(f, w):
    m, neg = w & (SIGN-1), w & SIGN
    if m < LO[f]:
        return (ONE, ONE-(1 << 23), w)[f]
    if m >= HI[f]:
        if m > INF:
            return w | (1 << 22)
        return (0 if neg else INF, 0 if neg else ONE, neg | ONE)[f]
    return None


def raw48(f, w):
    m = ((w & 0x7fffff) | 0x800000)
    s = ((w >> 23) & 255) + (f == 2) - 102
    assert 0 <= s <= 31
    return m << s


def construct(f, w, bank):
    high, low, shifts = bank
    z = raw48(f, w)
    k = z >> 48
    a, d = high[k], low[k]
    for i in range(1, 6):
        j = 64*(1+i) + ((z >> (48-6*i)) & 63)
        h, t = high[j], low[j]
        d = ((a*h & (U-1)) >> 4) + (a*t >> 32) + (d*h >> 32)
        a = a*h >> 32
        assert d < (1+2*i)*V < U
    c = (z & ((1 << 18)-1)) << 12
    b = a*V + d - (a*c >> 32)
    e = shifts[k]
    assert 4 < a < U and 4 < b < P
    return e, a, b


def rne(n, d):
    assert n > 0 and d > 0
    e = n.bit_length() - d.bit_length()
    e -= (n << max(0, -e)) < (d << max(0, e))
    e = max(e, -126)
    q, r = divmod(n << max(0, 23-e), d << max(0, e-23))
    den = d << max(0, e-23)
    q += (r+r > den) or (r+r == den and q & 1)
    return min(INF, q + ((e+126) << 23))


def project(f, w, a, d):
    # a/d is q. Exact rational endpoint projection, *not* an ISA implementation.
    if f == 0:
        return rne(a, d) if w & SIGN else rne(d, a)
    if f == 1:
        return rne(a if w & SIGN else d, a+d)
    return rne(d-a, d+a) | (w & SIGN)


def resolve(f, w, bank):
    y = route(f, w)
    if y is not None:
        return "direct", y, y, y
    e, a, b = construct(f, w, bank)
    # Both endpoints are deliberately included.
    for stage, lo, hi, scale in (("low", a-4, a+11, U), ("lift", b-4, b+27, P)):
        y, t = [project(f, w, v, scale << e) for v in (lo, hi)]
        if y == t:
            return stage, y, (e << 32) | a, b
    return "unresolved", None, (e << 32) | a, b


def witnesses():
    # odd multiples put the *linear* term at an output midpoint.
    for sign, s, limit in ((SIGN, 24, 25), (0, 23, 11)):
        for n in range(1, limit+1, 2):
            z = F(n, 1 << s)
            w = struct.unpack("<I", struct.pack("<f", float(z)))[0] | sign
            assert F(raw48(1, w), 1 << 48) == z and P*z**3 < 4
            center, q0 = 1-z+z*z/2, (2-z)/(2+z)
            h = int(P*center)
            l, r = enclosure(z)
            assert h == P*center and h-1 < P*q0 < P*l < P*r < h
            assert project(1, w, h-1, P) != project(1, w, h, P)
            yield w, h, n, s


@contextmanager
def oracle():
    import _ctypes
    for f, h in REF.items():
        assert sha(KIT / f) == h
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        p = Path(tmp)/("exact.dll" if os.name == "nt" else "exact.so")
        env = os.environ | dict.fromkeys(("TEMP", "TMP", "TMPDIR"), tmp)
        cmd = ["gcc", "-O2", "-std=c11", "-ffreestanding", "-fno-builtin", "-fPIC",
               "-fsanitize=undefined", "-fsanitize-undefined-trap-on-error", "-shared",
               "-include", str(KIT/"eik.h"), str(KIT/"template.c"), "-o", str(p)]
        subprocess.run(cmd, env=env, check=True, cwd=tmp, timeout=30)
        lib = ct.CDLL(str(p))
        try:
            calls = [getattr(lib, "eik_"+n) for n in NAMES]
            for fn in calls:
                fn.restype, fn.argtypes = ct.c_uint32, [ct.c_uint32]
            yield calls
        finally:
            (_ctypes.FreeLibrary if os.name == "nt" else _ctypes.dlclose)(lib._handle)
