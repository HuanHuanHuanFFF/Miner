"""Cyclic-shift read and arbitrary accepted subsets. No development or score inputs."""
from datetime import datetime
from decimal import Decimal, localcontext
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import platform

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
FN = ("exp", "sigmoid", "tanh")
N, M, S = 1024, 1 << 24, 1 << 31
R = N*N
LO, HI = 0x3d000000, 0x41800000
BITS, Q = 96, 1 << 96
FIX = "f96b45b27d7f281be14441f3f97a94d9418bae6175210c8be566351fad87f7a0"
START = 0xbf800000


def stamp():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def digest(b):
    return sha256(b).hexdigest()


def hx(w):
    return f"{w:08x}"


def dump(name, obj):
    (HERE/name).write_bytes((json.dumps(obj, indent=2, ensure_ascii=False)+"\n").encode())


def scale_exp(w):
    return ((w >> 23) & 255) - 127


def real(w):
    return F((1 << 23) | (w & 0x7fffff), 1 << (23-scale_exp(w)))


def ilog(y):
    e = y.numerator.bit_length()-y.denominator.bit_length()
    return e-int(y < F(2)**e)


@lru_cache(None)
def exp_interval(absword):
    x = real(absword)
    with localcontext() as c:
        c.prec = 80
        xd = Decimal(x.numerator) / x.denominator
        assert F(xd) == x
        # Python Decimal.exp is correctly rounded half-even.
        u = xd.exp()
        return F(u.next_minus()), F(u.next_plus())


@lru_cache(None)
def endpoint(f, w):
    def project(u):
        if f == "exp":
            return 1/u if w & S else u
        if f == "sigmoid":
            return 1/(1+u) if w & S else u/(1+u)
        assert f == "tanh"
        return (u*u-1)/(u*u+1)

    y, z = sorted(map(project, exp_interval(w & (S-1))))
    b = ilog(y)
    assert ilog(z) == b
    return y, z, b


def curvature(f, y):
    if f == "exp":
        return y
    if f == "sigmoid":
        d = min(y, 1-y)
        return d*(1-d)*(1-2*d)
    return 2*y*(1-y*y)


def min_pairs(total, boxes):
    q, r = divmod(total, boxes)
    return boxes*q*(q-1)//2 + q*r


def incidence_cap(count, pairs, banks=1):
    a, b = 0, count*N+1
    while a+1 < b:
        h = (a+b)//2
        if min_pairs(h, N*banks) > pairs:
            b = h
        else:
            a = h
    assert min_pairs(a, N*banks) <= pairs
    return a


def split_caps(d, k):
    """Common hit limits by shear, on the two constant-gap stretches."""
    def width(gap):
        return (3*Q-1)//(gap*k)+1
    assert 1 <= d < N and k > 0
    t = d*(N-1)
    # phi(m)=m. l'=(l-d) mod N; first d positions get the longer gap.
    return min(d, width(t+N)), min(N-d, width(t))


def costs(count, k):
    pt = pa = 0
    dt = da = 1
    for d in range(1, count):
        t = sum(split_caps(d, k))
        # Relative rotation delta=(phi(m)-phi(m+d)) mod N.
        # Gap on first stretch d*N+delta >= d*N. On second stretch
        # d*N+delta-N >= (d-1)*N+1, unless second stretch is empty.
        a = min(N, 2 + (3*Q-1)//(k*d*N) + (3*Q-1)//(k*((d-1)*N+1)))
        assert 0 < t <= a
        pt += t*(count-d)
        pa += a*(count-d)
        if t == N:
            dt = d+1
        if a == N:
            da = d+1
    # If two m's are >= dt apart they cannot both accept all l. For
    # complete coverage with one bank per m, at most dt m's per bank.
    return {"pairs_fixed": pt, "pairs_any": pa,
            "hits_fixed": incidence_cap(count, pt),
            "hits_any": incidence_cap(count, pa),
            "banks_for_all_fixed": (count+dt-1)//dt,
            "banks_for_all_any": (count+da-1)//da}


def segment(f, base, m, end):
    a, b = base+m*N, base+end*N-1
    y0, z0, u = endpoint(f, a)
    y1, z1, v = endpoint(f, b)
    count = end-m
    rec = {"m0": m, "count": count, "binades": [u, v]}
    if u != v:
        assert count == 1  # gift the crossing m; never use a bogus constant spacing.
        return rec | {"hits_fixed": N, "hits_any": N}
    assert scale_exp(a) == scale_exp(b)
    y, z = min(y0, y1), max(z0, z1)
    if f == "sigmoid":
        assert (z < F(1, 2)) == bool(base & S) and (y > F(1, 2)) == (not base & S)
    k = min(curvature(f, y), curvature(f, z)) * F(2)**(2*scale_exp(a)-23-u)
    lower = int(k*Q)
    assert lower > 0
    return rec | {"curvature_down_q96": lower} | costs(count, lower)


def row(f, base):
    # Locate every true binade change, not rounded-output binade changes.
    segments = []
    m = 0
    while m < N:
        b = endpoint(f, base+m*N)[2]
        lo, hi = m, N+1
        while lo+1 < hi:
            mid = (lo+hi)//2
            if endpoint(f, base+mid*N-1)[2] == b:
                lo = mid
            else:
                hi = mid
        end = max(m+1, lo)
        segments.append(segment(f, base, m, end))
        m = end
    return {"function": f, "base": hx(base),
            "hits_fixed": sum(s["hits_fixed"] for s in segments),
            "hits_any": sum(s["hits_any"] for s in segments), "segments": segments}


def main():
    start = stamp()
    assert digest((HERE/"FREEZE.md").read_bytes()) == FIX
    rows = [row(f, x+s) for f in FN for s in (0, S) for x in range(LO, HI, R)]
    assert len(rows) == 432
    summary = {}
    for f in FN:
        for s in (0, S):
            a = [r for r in rows if r["function"] == f and int(r["base"],16) & S == s]
            assert len(a) == 72
            summary[f+("-" if s else "+")] = {
                "words": len(a)*R,
                "vetoed_whole_rows_fixed": sum(r["hits_fixed"] < R for r in a),
                "vetoed_whole_rows_any": sum(r["hits_any"] < R for r in a),
                "mandatory_misses_fixed": sum(R-r["hits_fixed"] for r in a),
                "mandatory_misses_any": sum(R-r["hits_any"] for r in a),
                "max_bank_need_any": max(x.get("banks_for_all_any", 0) for r in a for x in r["segments"])}
    print(json.dumps(summary, indent=2))
    print(next(r for r in rows if r["function"] == "exp" and r["base"] == hx(START)))
    dump("screen.json", {"started": start, "finished": stamp(), "freeze_sha256": FIX,
          "python": platform.python_version(), "script_sha256": digest(Path(__file__).read_bytes()),
          "method": "Decimal.exp/80 outward neighbours, exact rational curvature then floor Q96; "
                    "incidence bound, not achieved hits or instructions. _any allows arbitrary phi(m).",
          "summary": summary, "rows": rows})


if __name__ == "__main__":
    main()
