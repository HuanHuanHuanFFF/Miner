"""Read-only verification of natural ranks and forbidden sets, independent of GCC."""
from functools import lru_cache
import gzip
from hashlib import sha256
from itertools import combinations
import json
from math import factorial, prod
from pathlib import Path
import struct


HERE = Path(__file__).resolve().parent
ONE = 1 << 192
S = 1 << 31


def dyadic(w):
    assert 0 < w >> 23 < 255
    return (0x800000 | (w & 0x7fffff)) << ((w >> 23)-127-23+192)


@lru_cache(maxsize=36864)
def bounds(a):
    # x/64 <= 1/4. Even for x/64 <= 1/2 each term's truncation
    # costs < 2 units and the whole positive tail after n=40 costs < 1.
    z = dyadic(a) >> 6
    assert z*64 == dyadic(a) and 0 < z <= ONE//2
    assert ONE*2 < (1 << 41)*factorial(41)
    term = lo = ONE
    for k in range(1, 41):
        term = (term*z)//(ONE*k)
        lo += term
    hi = lo+81
    for k in range(6):
        lo, hi = lo*lo//ONE, (hi*hi+ONE-1)//ONE
    return lo, hi


def verify(fn, w, rank):
    x, y = bounds(w % S)
    if fn == "exp":
        nums = (ONE, y, ONE, x) if w >= S else (x, ONE, y, ONE)
    elif fn == "sigmoid":
        nums = (ONE, y+ONE, ONE, x+ONE) if w >= S else (x, x+ONE, y, y+ONE)
    else:
        assert fn == "tanh" and (rank >= S) == (w >= S)
        rank %= S
        nums = (x*x-ONE*ONE, x*x+ONE*ONE, y*y-ONE*ONE, y*y+ONE*ONE)
    l, ld, h, hd = nums
    m = dyadic(rank)
    assert (dyadic(rank-1)+m)*ld < 2*l*ONE <= 2*h*ONE
    assert (dyadic(rank+1)+m)*hd > 2*h*ONE


@lru_cache(maxsize=1024)
def max_size(edges, live):
    # Enumerate all admissible masks, not a maximum clique recurrence.
    allowed = [0]
    for v in range(16):
        if live & (1 << v):
            adj = sum(1 << u for u in range(v) if (u, v) in edges)
            allowed += [x | (1 << v) for x in allowed if not x & adj]
    return max(x.bit_count() for x in allowed)


def forbidden(num, mod):
    return min(num % mod, (-num) % mod) > 510


def replay():
    doc = json.loads((HERE/"screen.json").read_bytes())
    plan = json.loads((HERE/"budget.json").read_bytes())
    raw = gzip.decompress((HERE/"ranks.u32le.gz").read_bytes())
    assert sha256(raw).hexdigest() == doc["plain_sha256"]
    assert len(raw) == 221184*4
    for name, h in plan["bound_input_sha256"].items():
        assert sha256((HERE/name).read_bytes()).hexdigest() == h
    D = (1 << 14)
    Q = (1 << 16)
    assert len(doc["rows"]) == 432
    pair, both, cells = 0, 0, 0
    for n, row in enumerate(doc["rows"]):
        fn = ("exp", "sigmoid", "tanh")[n//144]
        b = 0x3d000000+((n%72) << 20)+((n//72)%2)*S
        assert row["fn"] == fn and int(row["base"], 16) == b
        ranks = {}
        for s, stripe in enumerate(doc["stripes"]):
            for i, r in enumerate(stripe):
                assert r == ((-1)**s*(s//2+1+i*D)) % Q
                offset = 2048*n + 64*(s*4+i)
                for q, rank in enumerate(struct.unpack_from("<16I", raw, offset)):
                    w = b+q*Q+r
                    assert w not in ranks
                    verify(fn, w, rank)
                    ranks[w] = rank
        edges, live = set(), 65535
        for k in range(1, 5):
            sub, sub_live = set(), 65535
            for q in range(16):
                lane = b+q*Q
                for r in (k, D-k):
                    a, c, d, e = [lane+r+u*D for u in range(4)]
                    assert len({((w >> 16) ^ w**2) % 16 for w in (a, c, d, e)}) == 1
                    z = lambda w: (w*w >> 16) & 65535
                    assert (z(a)-z(c)-z(d)+z(e)) % Q == 16384
                    if forbidden(256*(ranks[a]+ranks[e]-ranks[c]-ranks[d]), 16384):
                        sub_live &= ~(1 << q)
                        live &= ~(1 << (q ^ (k*k % 16)))
            for p, q in combinations(range(16), 2):
                for r in range(k, Q, D):
                    a, c = b+p*Q+r, b+q*Q+r
                    d, e = a+Q-2*r, c+Q-2*r
                    if forbidden(256*(ranks[a]+ranks[d]-ranks[c]-ranks[e]), Q):
                        sub.add((p, q))
                        edges.add(tuple(sorted((((w >> 16) ^ w**2) % 16 for w in (a, c)))))
                        break
            cells += max_size(frozenset(sub), sub_live)
            assert (int(row["independent_cells"], 16) >> (16*(k-1))) % Q == sub_live
        assert live == int(row["live"], 16)
        encoded = sum(1 << i for i, e in enumerate(combinations(range(16), 2)) if e in edges)
        assert encoded == int(row["edge_mask"], 16)
        edges = frozenset(edges)
        assert max_size(edges, 65535) == row["pair_max"]
        assert max_size(edges, live) == row["both_max"]
        pair += row["pair_max"]
        both += row["both_max"]
    assert pair == doc["summary"]["all"]["sum_pair_max"]
    assert both == doc["summary"]["all"]["both_max"] and cells == plan["cell_bound_sum"]
    for case in plan["cases"].values():
        inst = prod((v["changed"]/v["control"])**((.55, .30, .05)[int(k[-1])]/6)
                    for k, v in case["lanes"].items())
        for variant, (rv, arm) in plan["package_bytes"].items():
            ratio = inst*((65536+rv)*(65536+arm)/((65536+18960)*(65536+20500)))**.25
            assert abs(ratio-case["ratios"][variant]) < 1e-12
    return {"ranks_strictly_within_RNE_midpoints": len(raw)//4, "pair_only": pair,
            "masks": both, "cells": cells, "recombined_cases": len(plan["cases"]),
            "scope": "integer enclosure + all conflict graphs and cardinalities, "
                     "recombine budget lane fields only; no target execution"}


if __name__ == "__main__":
    result = json.dumps(replay(), indent=2)
    (HERE/"audit.json").write_bytes((result+"\n").encode())
    print(result)
