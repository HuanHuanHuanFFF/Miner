"""Construct coefficients by exact intervals; exhaust the finite terminal sets."""
from fractions import Fraction as F
from hashlib import sha256
from math import factorial
from pathlib import Path
import json
import struct
import time

import numpy as np

HERE = Path(__file__).resolve().parent
Q, LO, SIGN = 32768, 0x3f400000, 1 << 31
NAMES = ("exp+", "exp-", "sigmoid+", "sigmoid-", "tanh")
E = (1, -2, -1, -2, -1)
BASE = [(126+e) << 23 for e in E]
HOT, COLD = 4, 64


def sha(p):
    return sha256((HERE/p).read_bytes()).hexdigest()


def save(name, result):
    (HERE/name).write_bytes((json.dumps(result, indent=2)+"\n").encode())


def box(g, x):
    """Exact dyadic x; positive Taylor sum below exp(z) for 0<z<=2."""
    z = x*(1+(g == 4))
    assert 0 < z <= 2
    t = a = F(1)
    for n in range(1, 57):
        t *= z/n
        a += t
    b = a+2*t*z/57
    d = 1 << 160
    a, b = F(int(a*d), d), F(int(b*d)+1, d)
    assert 0 < b-a < F(1, 1 << 150)
    fn = (lambda v: v, lambda v: 1/v, lambda v: v/(1+v),
          lambda v: 1/(1+v), lambda v: (v-1)/(v+1))[g]
    return sorted((fn(a), fn(b)))


def derivatives(g):
    f = ((0, 1), (0, -1), (0, 1, -1), (0, -1, 1), (1, 0, -1))[g]
    p = [0, 1]
    for _ in range(6):
        yield p
        u = [0]*(len(p)+len(f)-2)
        for i, c in enumerate(p[1:], 1):
            for j, k in enumerate(f):
                u[i+j-1] += i*c*k
        p = u


def nearest(x):
    a, b = [int(v+F(1, 2)) if v >= 0 else -int(-v+F(1, 2)) for v in x]
    assert a == b
    return a


def grid(x, shift=0, mul=1):
    return [(v-shift)*mul for v in x]


def coefficients(g, j):
    c = F(385+2*j, 512)
    y, scale = box(g, c), 1 << (31-E[g])
    for a in (c-F(1, 512), c+F(1, 512)):
        l, r = box(g, a)
        assert (1 << 31)+128 < scale*l < scale*r < (1 << 32)-128
    p = list(derivatives(g))
    v = []
    for i, poly in enumerate(p[:5]):
        v.append([scale*sum(k*(y[end if k >= 0 else 1-end]**n)
                           for n, k in enumerate(poly))/(factorial(i) << (9*i))
                  for end in (0, 1)])
    # Both endpoints are in this binade, and each function is monotone.
    top = F(2)**(1+E[g])
    err = F(sum(abs(k)*top**n for n, k in enumerate(p[5]))*scale, 120 << 45)
    B = nearest(v[0])+128
    A = nearest(grid(v[1], 0, F(1, Q)))
    L = nearest(grid(v[1], Q*A, Q))+Q//2
    C = nearest(grid(v[2], 0, Q))+Q//2
    D = nearest(v[3])
    b = nearest(grid(v[0], B-128, Q))
    d = nearest(grid(v[3], D, Q))
    f = nearest(grid(v[4], 0, Q))
    # Centred r1,r2, unsigned r0, nearest quantizations, five-term Taylor.
    hot_bound = 3+F(1, Q)+max(map(abs, v[4]))+err
    cold_bound = F(5, 2)+4+Q*err
    assert hot_bound < HOT and cold_bound < COLD
    n2 = abs(C)+abs(D)*Q
    n1 = abs(L)+((n2+Q-1)//Q)*Q
    n0 = ((n1+Q-1)//Q)*Q
    assert max(n2, n1, n0) < SIGN
    extent = abs(A)*Q + (n0+Q-1)//Q
    assert extent+128 < B < 2*SIGN-extent-128
    cold_max = (abs(f)+abs(d)+Q+3)*Q
    assert cold_max < SIGN
    row = (B, L, C, A, D, b, d, f)
    struct.pack("<Iiihhhhh", *row)
    return row, [hot_bound, cold_bound, n2, n1, n0, cold_max]


def exact_sign(g, j, i):
    x = F((192+j)*65536+i, 1 << 24)
    l, h = box(g, x)
    a, b = [int(y*(1 << (23-E[g]))+F(1, 2)) for y in (l, h)]
    assert a == b
    return a


def work(g, j, row):
    B, L, C, A, D, b, d, f = row
    t = np.arange(-Q, Q, dtype=np.int64)
    N2 = C+D*t
    N1 = L+(N2 >> 15)*t
    N0 = (N1 >> 15)*t
    p = B+A*t+(N0 >> 15)
    idx = np.flatnonzero(((p+HOT) & 255) < HOT*2)
    a = t[idx]
    s = ((p[idx]+128) >> 8)
    init = (((p[idx]+128) & 255)-128)*Q
    r0 = N0[idx] & 32767
    r1, r2 = [(n[idx] & 32767)-16384 for n in (N1, N2)]
    def z(keep, fine):
        v = (((f*a) >> 15)+d)*fine
        v = ((v*a) >> 15)+r2*keep
        v = ((v*a) >> 15)+r1*keep
        return init+((v*a) >> 15)+r0*keep+b*fine
    v = z(1, 1)
    assert np.max(abs(v-init)) < HOT*Q
    rank = s-(v < 0)
    undecided = np.flatnonzero((v+COLD) < COLD*2)
    undecided = undecided[v[undecided] >= -COLD]
    pins = []
    for k in undecided:
        i = int(idx[k])
        true = exact_sign(g, j, i)
        assert true in (s[k], s[k]-1)
        rank[k] = true
        pins.append([i, int(v[k]), int(true == s[k]), f"{BASE[g]+true:08x}"])
    M = next(m for m in range(65536)
             if all(((m*(2*i+1)) >> 15) & 1 == side for i, _, side, _ in pins))
    def wrong(r):
        return int(np.count_nonzero(r != rank))
    counts = [len(idx), len(pins), wrong(p[idx] >> 8), wrong(s-(z(0, 1) < 0)),
              wrong(s-(z(1, 0) < 0)), wrong(s-(v < 0))]
    first = [int(idx[0]), int(idx[-1])]
    return M, counts, pins, first


def main():
    started = time.monotonic()
    hot, cold, data, checks = [], [], [], []
    for g in range(5):
        for j in range(64):
            row, bounds = coefficients(g, j)
            checks.append(bounds)
            M, counts, pins, first = work(g, j, row)
            hot.append(row[:5])
            cold.append(row[5:]+(M,))
            data.append({"counts": counts, "terminal": pins, "cold_edges": first})
    binary = (b"".join(struct.pack("<Iiihh", *a) for a in hot)
              + b"".join(struct.pack("<hhhH", *a) for a in cold))
    assert len(binary) == 7680
    (HERE/"rows.bin").write_bytes(binary)
    def table(name, rows):
        return ("static const struct "+name+" "+name+"s[320] = {\n"+
                "".join("  {"+", ".join(map(str, r))+"},\n" for r in rows)+"};\n")
    (HERE/"bank.inc").write_bytes((table("head", hot)+table("tail", cold)).encode())
    def total(rows):
        return [sum(v) for v in zip(*(d["counts"] for d in rows))]
    result = {"freeze_sha256": sha("FREEZE.md"), "driver_sha256": sha("design.py"),
              "table_sha256": sha("rows.bin"), "include_sha256": sha("bank.inc"),
              "hot_bytes": 5120, "cold_bytes": 2560, "hot_guard": HOT, "cold_guard": COLD,
              "max_bound_hot_cold_n2_n1_n0_cold_product": [str(max(t)) for t in zip(*checks)],
              "word_count": len(data)*65536,
              "fields": "guarded terminal wrong_naive wrong_coeff_only wrong_rem_only wrong_without_M",
              "by_chart": {k: total(data[64*i:64*i+64]) for i, k in enumerate(NAMES)},
              "total": total(data), "max_pins_per_row": max(len(d["terminal"]) for d in data),
              "max_M": max(x[-1] for x in cold), "numpy": np.__version__,
              "seconds": round(time.monotonic()-started, 3), "rows": data}
    save("design.json", result)
    print(result["total"], result["max_pins_per_row"], result["max_M"])
    print([round(float(F(x)), 7) for x in result["max_bound_hot_cold_n2_n1_n0_cold_product"]])


if __name__ == "__main__":
    main()
