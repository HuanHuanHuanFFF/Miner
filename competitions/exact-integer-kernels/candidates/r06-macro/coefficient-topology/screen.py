"""Frozen, integer-only run-time model; proof/bank check and develop-word census."""

from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
import json
import math
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
Q, MASK, SIGN = 1 << 40, (1 << 23) - 1, 1 << 31
LO, HI = 0x3d000000, 0x41800000
EXP_ERR, D_ERR = 90, 164
FN = ("exp", "sigmoid", "tanh")
MODES = ("exp+", "exp-", "sigmoid+", "sigmoid-", "tanh")
SCALE = 1 << 176


def p2(e):
    return F(2)**e


def digest(data):
    return sha256(data).hexdigest()


def write_json(name, data):
    (HERE/name).write_bytes((json.dumps(data, indent=2)+"\n").encode("ascii"))


def expo(a):
    b = a.numerator.bit_length()-a.denominator.bit_length()
    return b-int(a<p2(b))


def exp_decimal(a):
    with localcontext(prec=76):
        x = Decimal(a.numerator)/Decimal(a.denominator)
        assert F(x) == a
        v = x.exp()  # Decimal.exp is correctly rounded; expand to both neighbours.
        return F(v.next_minus()), F(v.next_plus())


def ceildiv(a, b):
    return -((-a)//b)


@lru_cache(maxsize=100_000)
def exp_oracle(a):
    """Independent directed integer positive series, with an exact tail bound."""
    x, y = abs(a.numerator), a.denominator
    assert x <= 32*y
    tl = th = low = high = SCALE
    for k in range(1, 161):
        tl = tl*x//(y*k)
        th = ceildiv(th*x, y*k)
        low, high = low+tl, high+th
    high += 2*ceildiv(th*x, 161*y)  # ratio from term 161 onward <=32/162<1/2.
    if a < 0:
        low, high = SCALE*SCALE//high, ceildiv(SCALE*SCALE, low)
    return F(low, SCALE), F(high, SCALE)


def bank():
    def quant(a, b, scale):
        l, h = round(a*scale), round(b*scale)
        assert l == h
        return l

    A, B = [], []
    for g in range(-32, 16):
        a, b = exp_decimal(F(g))
        l, u = exp_oracle(F(g))
        n = expo(a) if g else 0
        assert g == 0 or expo(b) == expo(l) == expo(u) == n
        m = quant(a, b, p2(40-n))
        assert quant(l, u, p2(40-n)) == m and Q <= m < 2*Q
        assert -47 <= n <= 21
        A.append(((n+64) << 48) | m)
    for k in range(32):
        x = F(2*k+1, 64)
        m = quant(*exp_decimal(x), Q)
        assert quant(*exp_oracle(x), Q) == m and Q < m < 3*Q
        B.append(m)
    R = [round(F(128*Q, 128+h)) for h in range(129)]
    H = [round(F(Q, math.factorial(k)*64**k)) for k in range(5)]
    blob = struct.pack("<214Q", *A, *B, *R, *H)
    return blob


def prove():
    d = F(1, Q)
    # e^1 < 11/4; bound from the first five terms and the ratio <=1/6.
    assert sum((F(1, math.factorial(i)) for i in range(5)), F(0)) + F(1, 100) < F(11, 4)
    c = 1 + (2+F(11, 4))/2 + d/4
    assert c < 4 and F(11, 2)+4*d < 6
    H = 5 + F(Q, 120*64**5)/(1-F(1, 384))
    assert H < 14 and 1+4*F(64, 63)+6*14 < EXP_ERR
    # Choose beta from C. At fixed M, 2^n<=1/4 and 90/4 ticks bound
    # its displacement from true exp. The rational fractional bound is
    # monotone in true P0 because (1-b)/63 > b.
    b = F(1, 256)+24*d
    assert (1-b)/63>b and (F(1, 63)+b)/(2-b) < F(1, 96)
    assert F(1, 63)+b+d < F(1, 32)
    assert 2+F(1, 64)<3 and F(1, 96)+3*d < F(1, 95)
    assert (1+F(1, 95))*(2+F(2, 95**2))+1 < 4  # rounded G at fixed W
    assert 3*F(95, 94)**2 < 4  # discrepancy between W and ideal U(M)
    assert F(Q, 96**6)/(1-F(1, 96)) < 2
    assert 1+4+4+2+F(95, 94)/2 < 12  # reciprocal I, include R rounding
    assert EXP_ERR+1+6*12 < D_ERR
    assert 128*F(6, 1 << 11) < F(1, 2)  # small h=0 path
    # Physical error after positive projection with one directed shift.
    assert D_ERR//4+1 == 42 and D_ERR//2+1 == 83
    assert F(83, 2048) < F(1, 16)
    return {
        "H_taylor_plus_rounding_in_Q40_ticks_upper": str(H),
        "joined_C_error_ticks_strict": 4,
        "final_M_error_ticks_strict": EXP_ERR,
        "inverse_innovation_abs_upper": "1/96",
        "D_before_binary_exponent_error_ticks_strict": D_ERR,
        "physical_bound_ULP": dict(zip(MODES, map(str, (
            F(90, 1<<17), F(90, 1<<17), F(42, 1<<16), F(164, 1<<16), F(83, 2048),
        )), strict=True)),
    }


class Model:
    def __init__(self, blob):
        self.A = struct.unpack_from("<48Q", blob, 0)
        self.B = struct.unpack_from("<32Q", blob, 48*8)
        self.R = struct.unpack_from("<129Q", blob, (48+32)*8)
        self.H = struct.unpack_from("<5Q", blob, (48+32+129)*8)

    @staticmethod
    def addr(f, word):
        a, sign = word & (SIGN-1), word >> 31
        if not LO <= a < HI:
            return None
        M = (a & MASK) | (1<<23)
        k = (a>>23)-122+int(f=="tanh")
        j, L = M>>(23-k), (M<<k)&MASK
        if sign or f != "exp":
            j, L = -j-int(L!=0), (-L)&MASK
        return j, L

    @staticmethod
    def mul(a, b):
        return (a*b)>>40

    @lru_cache(maxsize=1536)
    def row(self, j):
        g, k = j>>5, j&31
        rec, B = self.A[g+32], self.B[k]
        n, A = (rec>>48)-64, rec&((1<<48)-1)
        C = self.mul(A, B)
        assert Q-1 <= C < 6*Q
        return n, C

    def box(self, f, w):
        a = self.addr(f, w)
        if a is None:
            return None
        j, L = a
        n, C = self.row(j)
        P = self.H[4]
        r = L-(1<<22)
        for k in range(3, -1, -1):
            P = self.H[k]+((P*r)>>22)
        M = self.mul(C, P)
        assert 0<M<6*Q
        if f == "exp":
            return (M, 40-n, EXP_ERR, w>>31, n, None)
        assert n <= -2
        p = 1-n
        h = 0 if n <= -11 else ((C>>32)+(1<<(p-1)))>>p
        assert h == ((C+(1<<(p+31)))>>(p+32)) and 0<=h<=128
        R = self.R[h]
        delta = (M>>-n)-(h<<33)
        W = self.mul(delta, R)
        assert abs(delta)*32<Q and abs(W)*95<Q
        W2 = self.mul(W, W)
        W4 = self.mul(W2, W2)
        G = self.mul(Q-W, Q+W2+W4)
        I = self.mul(R, G)
        D = self.mul(M, I)
        if f == "tanh":
            return (Q-(D>>(-n-1)), 40, 83, w>>31, n, h)
        if w & SIGN:
            return (D, 40-n, D_ERR, 1, n, h)
        return (Q-(D>>-n), 40, 42, 0, n, h)


def rne_ratio(a):
    b = expo(a)
    assert -126 <= b <= 126
    k = round(a*p2(23-b))
    return ((b+126)<<23)+k


def guard(box, f):
    N, p, E, s, n, h = box
    b = (N-E).bit_length()-1
    r = b-23
    U = 1<<r
    assert 4*E<U  # the upper endpoint is less than half a lower ULP past the seam.
    Z = N+(U>>1)
    v = Z&(U-1)
    if E<v<U-E:
        q = Z>>r
        assert (1<<23) <= q <= (1<<24)
        word = ((b-p+126)<<23)+q
        return word | ((s<<31) if f=="tanh" else 0)
    return None


def mode(f, w):
    return f if f=="tanh" else f+("-" if w&SIGN else "+")


def rawval(w):
    a = w & (SIGN-1)
    return ((a&MASK)+(1<<23))*p2((a>>23)-150)


def coordinate(f, w):
    x = rawval(w)
    if f=="exp":
        return -x if w&SIGN else x
    return -x*(1+(f=="tanh"))


def true_box(f, w, y):
    a, b = exp_oracle(y)
    if f=="exp":
        return a,b
    da,db = a/(1+a), b/(1+b)
    if f=="tanh":
        return 1-2*db, 1-2*da
    return (da,db) if w&SIGN else (1-db,1-da)


def fixed_grid(f):
    words = {((e+127)<<23)+(k<<15)+(1<<14)
             for e in range(-5, 4) for k in range(256)}
    # Three fixed neighborhoods, and both sides of each reachable row seam.
    for w in (0x3d000000, 0x3f200000, 0x40800000):
        words.update(range(w, w+1024))
    axis = 64 if f=="tanh" else 32
    for k in range(axis//32, 16*axis+1):
        w = rne_ratio(F(k,axis))
        assert rawval(w)==F(k,axis)
        words.update(u for u in (w-1,w,w+1) if LO<=u<HI)
    return sorted(w|s for w in words for s in (0,SIGN))


def guard_controls():
    # Exercise the asymmetric spacing on both sides of exact powers of two,
    # strict comparisons at the two error-tick boundaries and both parities.
    counts = Counter()
    for b in (35,39,40,41,42):
        for E in (42,83,90,164):
            U,S = 1<<(b-23),1<<b
            for mid in (S-U//4, S, S+U//2, S+3*U//2):
                for d in (-E-1,-E,-E+1,-1,0,1,E-1,E,E+1):
                    N = mid+d
                    a = rne_ratio(F(N-E,Q))
                    z = rne_ratio(F(N+E,Q))
                    v = guard((N,40,E,0,0,None),"exp")
                    assert v is None or a==z==v
                    counts["synthetic_controls"] += 1
                    counts["guard_accepted"] += int(v is not None)
    return dict(counts)


def audit(blob):
    m = Model(blob)
    counts, rows = {f:Counter() for f in MODES}, {f:set() for f in MODES}
    examples, ranges = {}, {}
    for f in FN:
        for w in fixed_grid(f):
            v = mode(f,w)
            y = coordinate(f,w)
            j,L = m.addr(f,w)
            assert j == math.floor(32*y) and L == (32*y-j)*(1<<23)
            rows[v].add(j)
            box = m.box(f,w)
            N,p,E,s,n,h = box
            if h is not None:
                rr = ranges.setdefault(v, [128, 0])
                rr[:] = min(h,rr[0]),max(h,rr[1])
            a,b = true_box(f,w,y)
            den = 1<<p
            assert F(N-E,den)<a<=b<F(N+E,den)
            sign = w&SIGN if f=="tanh" else 0
            target = rne_ratio(a) | sign
            assert target==(rne_ratio(b)|sign)
            q = guard(box,f)
            nominal = rne_ratio(F(N,den))|sign
            cc = counts[v]
            cc["pairs"] += 1
            if q is None:
                cc["decline"] += 1
            else:
                assert q==target
                cc["accepted"] += 1
            if nominal!=target:
                assert q is None
                cc["unguarded_wrong"] += 1
                if v not in examples:
                    assert abs(target-nominal)==1
                    mid = (rawval(target)+rawval(nominal))/2
                    ml,mh = (a-mid)*den,(b-mid)*den
                    assert ml>0 or mh<0
                    examples[v] = {"raw": f"{w:08x}", "row": j, "N": N, "p": p, "E": E,
                                   "nominal": f"{nominal:08x}", "true": f"{target:08x}",
                                   "true_midpoint_offset_in_ticks_times_2p20_enclosure":
                                       [math.floor(ml*(1<<20)),math.ceil(mh*(1<<20))]}
    assert list(map(len, rows.values())) == [511,512,512,512,1023]
    for f in FN:
        for w in (0, SIGN, 1, SIGN|1, LO-1, SIGN|LO-1, HI, HI|SIGN,
                  0x7f800000, 0xff800000, 0x7f800001, 0xffc00000):
            assert m.box(f,w) is None
    return {
        "scope": "fixed natural develop grid and reachable-row seams, no official references or scoring/Hard/confirmation words",
        "counts": {v:dict(cc, rows_exercised=len(rows[v])) for v,cc in counts.items()},
        "distinct_rows_union": len(set().union(*rows.values())),
        "selector_ranges_seen": ranges,
        "guard_controls": guard_controls(),
        "first_unguarded_error_each": examples,
    }


def main():
    proof = prove()
    blob = bank()
    assert len(blob) == 1712
    result = audit(blob)
    result.update(proof=proof, banks_bytes=len(blob), bank_sha256=digest(blob),
                  layout_sha256=digest((HERE/"LAYOUT.md").read_bytes()),
                  model_sha256=digest(Path(__file__).read_bytes()))
    (HERE/"state.u64le").write_bytes(blob)
    write_json("screen.json",result)
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    main()
