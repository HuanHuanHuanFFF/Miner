"""Strict outward positive exp and exact RNE for the local research scripts."""
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import struct
from time import strftime

HERE = Path(__file__).resolve().parent
Q_BITS = 192
Q = 1 << Q_BITS
L = 1 << 23
SIGN = 1 << 31
LO, HI = 0x3d000000, 0x41000000  # central common z axis
CHARTS = ("D", "S", "T")


def stamp():
    return strftime("%Y-%m-%dT%H:%M:%S%z")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def dump(name, obj):
    (HERE / name).write_bytes((json.dumps(obj, indent=2) + "\n").encode("utf-8"))


def hx(w):
    return f"{w:08x}"


def up(a, b):
    return -(-a // b)


def parts(w):
    e = w >> 23
    assert 0 <= e < 255
    return (w & (L - 1)) + (L if e else 0), 150 - max(e, 1)


def at_scale(w, q):
    m, p = parts(w)
    assert m % (1 << max(0, p-q)) == 0
    return (m << max(0, q-p)) >> max(0, p-q)


def seed_word(x):
    return struct.unpack("<I", struct.pack("<f", x))[0]


def boxmul(a, b):
    return a[0]*b[0] // Q, up(a[1]*b[1], Q)


def exp_series(n, p):
    """e**(n/2**p); reduce to [0,1), 52 positive terms + geometric tail."""
    assert n >= 0 and p >= 0
    if n == 0:
        return Q, Q
    scale = max(0, n.bit_length() - p)
    d = 1 << (p + scale)
    a = b = lo = hi = Q
    for k in range(1, 53):
        a = a*n // (k*d)
        b = up(b*n, k*d)
        lo += a
        hi += b
    hi += up(b*n*54, 53*(54*d-n))
    for _ in range(scale):
        lo = lo*lo // Q
        hi = up(hi*hi, Q)
    return lo, hi


exp = lru_cache(maxsize=32768)(exp_series)


class Walk:
    """At most one directed multiply per monotone phase step within a slice."""
    def __init__(self, oracle=exp):
        self.oracle = oracle
        self.state = None

    def __call__(self, n, p):
        if self.state is not None:
            a, t, w = self.state
            s = max(p, t)
            diff = (n << (s-p)) - (a << (s-t))
            if diff == 0:
                return w
            if 0 < diff < (1 << s):
                w = boxmul(w, self.oracle(diff, s))
                self.state = (n, p, w)
                return w
        w = self.oracle(n, p)
        self.state = (n, p, w)
        return w


def cmp(a, b):
    if a[1] < b[0]:
        return -1
    assert a[0] > b[1], (a, b)
    return 1


def plus1(a):
    return a[0]+Q, a[1]+Q


def rn(n, d):
    """Integers, ties-even, includes signed coefficient quantization."""
    a, r = divmod(n, d)
    return a + (2*r > d or (2*r == d and (a & 1)))


def raw(n, d):
    """RNE binary32 nonnegative outputs no larger than one."""
    assert d > 0 and 0 <= n <= d
    if n == 0:
        return 0
    e = n.bit_length() - d.bit_length()
    if (n << max(0, -e)) < (d << max(0, e)):
        e -= 1
    e = max(e, -126)
    return ((e+126) << 23) + rn(n << (23-e), d)


def projected(chart, d):
    # d is 1/D in Q units (large integer, not rounded D).
    k = 0 if chart == "D" else 1 if chart == "S" else 2
    return raw(Q, d) if k == 0 else raw(d-k*Q, d)


def output(chart, d):
    a, b = (projected(chart, x) for x in d)
    assert a == b, (chart, d, hx(a), hx(b))
    return a


def signed_input(w, f):
    if f == "T":
        assert (w >> 23) >= 2  # these tanh witnesses use normal z and x
        return w - L
    return w | SIGN if f == "D" else w
