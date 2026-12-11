"""Freeze-set exact RNE and real-quadratic inverse cutoff certificates, no candidate synthesis."""
from decimal import Context, Decimal, localcontext
from fractions import Fraction as F
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import struct
from datetime import datetime
from time import perf_counter

HERE = Path(__file__).resolve().parent
LO, HI, SHIFT = 0x3d000000, 0x41800000, 19
STEP, COUNT = 1 << SHIFT, (HI - LO) >> SHIFT
MANT, SIGN = (1 << 23) - 1, 1 << 31
NAMES = ("sigmoid+", "sigmoid-", "tanh")
ANCHORS = tuple((2*i+1) << 14 for i in range(16))
GRID = (0,) + ANCHORS + (STEP-1,)
Q = 50
ASSERTED_FIRST = (0, 5, 10, 15)
QUARTETS = sorted(combinations(range(16), 4),
                  key=lambda j: (j != ASSERTED_FIRST, j[0]-j[-1], j))
MASKS = (1, 2, 4, 3, 5, 6, 7)
ASSIGNS = {k: tuple(a for a in product((i for i in range(3) if k & (1 << i)), repeat=4)
                    if sum(1 << i for i in set(a)) == k) for k in MASKS}


def stamp():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def digest(b):
    return sha256(b).hexdigest()


def dump(name, data):
    (HERE/name).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def dyadic(w):
    assert 0 < (w >> 23) < 255
    return F((w & MANT) | 1 << 23) * F(2)**((w >> 23)-150)


def ebin(x):
    assert x > 0
    e = x.numerator.bit_length() - x.denominator.bit_length()
    return e - (x < F(2)**e)


def rn(x):
    e = ebin(x)
    v = x * F(2)**(23-e)
    k, r = divmod(v.numerator, v.denominator)
    return ((e+126) << 23) + k + (2*r > v.denominator or
                                  2*r == v.denominator and k & 1)


def boxes(w):
    z = dyadic(w)
    with localcontext(Context(prec=78)):
        x = Decimal(z.numerator) / Decimal(z.denominator)
        assert F(x) == z
        a = x.exp()
        l, h = 1/(1+F(a.next_plus())), 1/(1+F(a.next_minus()))
    return ((1-h, 1-l), (l, h), (1-2*h, 1-2*l))


def data(w):
    out, ex = [], []
    for a, b in boxes(w):
        assert a < b and rn(a) == rn(b) and ebin(a) == ebin(b)
        out.append(rn(a))
        ex.append(ebin(a))
    return out, ex


def mids(w, lane):
    lo = (dyadic(w-1)+dyadic(w))/2
    hi = (dyadic(w)+dyadic(w+1))/2
    if lane == 1:
        lo, hi = 1-hi, 1-lo  # oriented output rank decreases with +z
    elif lane == 2:
        lo, hi = (1+lo)/2, (1+hi)/2
    a, b = lo*(1 << Q), hi*(1 << Q)
    assert a.denominator == b.denominator == 1 and a < b
    return a.numerator, b.numerator


def seam(base, e0, e1, k):
    s = 1 if e1 > e0 else -1
    assert e0 != e1
    ans = []
    for to in range(e0+s, e1+s, s):
        l, r = 0, STEP-1
        while r-l > 1:
            mid = (l+r)//2
            ok = (ebin(boxes(base+mid)[k][0])-to)*s >= 0
            if ok:
                r = mid
            else:
                l = mid
        a, b = data(base+l), data(base+r)
        assert a[1][k] == to-s and b[1][k] == to
        ans.append({"inputs": [f"{base+l:08x}", f"{base+r:08x}"],
                    "output_words": [f"{a[0][k]:08x}", f"{b[0][k]:08x}"],
                    "true_exponents": [a[1][k], b[1][k]]})
    return ans


def det(x0, x1, x2, x3, a1, a2, a3):
    # det[1, x, x^2, r], with r translated by its first value.
    u, v, w = x1-x0, x2-x0, x3-x0
    return a1*v*w*(w-v) - a2*u*w*(w-u) + a3*u*v*(v-u)


def witness(q, mask):
    assignments = ASSIGNS[mask]
    for i0, i1, i2, i3 in QUARTETS:
        a, b, c, d = q[i0], q[i1], q[i2], q[i3]
        a1, a2, a3 = ANCHORS[i1]-ANCHORS[i0], ANCHORS[i2]-ANCHORS[i0], ANCHORS[i3]-ANCHORS[i0]
        for k0, k1, k2, k3 in assignments:
            A, B, C, D = a[k0], b[k1], c[k2], d[k3]
            for side in (0, 1):
                # sign (-,+,-,+); for side=0 use upper bounds (lo cut)
                # at negative signs, and lower bounds (hi cut) at positive signs.
                xx = A[side], B[1-side], C[side], D[1-side]
                if not (xx[0] < xx[1] < xx[2] < xx[3]):
                    continue
                z = det(*xx, a1, a2, a3)
                if (z > 0 if side == 0 else z < 0):
                    return {"nodes": [i0, i1, i2, i3], "lanes": [k0, k1, k2, k3],
                            "side_at_first": side, "determinant": z}
    return None


def check_row(idx, samples):
    xs = [a[0] for a in samples]
    e0, e1 = samples[0][1], samples[-1][1]
    base = LO + idx*STEP
    q = [[mids(w, k) for k, w in enumerate(row)] for row in xs[1:-1]]
    certificates = {}
    for k in MASKS:
        if any(a & k == a for a in certificates):
            continue
        cert = witness(q, k)
        if cert is not None:
            certificates[k] = cert
    skips = {}
    el = 0
    for k in range(3):
        if e0[k] != e1[k]:
            skips[NAMES[k]] = {"reason": "crosses_true_binade",
                               "seams": seam(base, e0[k], e1[k], k)}
            continue
        first = (e0[k]+127) << 23
        if any(not (first < y < first+MANT) for y in (xs[0][k], xs[-1][k])):
            skips[NAMES[k]] = {"reason": "rounded_endpoint_cannot_use_two_same_binade_neighbors"}
            continue
        el |= 1 << k
    permitted = [k for k in (0,)+MASKS if k & el == k and not any(a & k == a for a in certificates)]
    return {"z_start": f"{base:08x}", "endpoint_true_exponents": [e0,e1],
            "eligible_by_binade_mask": el, "skips_by_binade": skips,
            "minimal_veto_masks": certificates, "possible_masks": permitted}


def main():
    start, wall = stamp(), perf_counter()
    rows, buf = [], bytearray()
    for i in range(COUNT):
        z = LO + i*STEP
        samples = [data(z+r) for r in GRID]
        for out, _ in samples:
            buf += struct.pack("<III", *out)
        rows.append(check_row(i, samples))
    compressed = gzip.compress(buf, mtime=0)
    (HERE/"natural.u32le.gz").write_bytes(compressed)
    solo = [sum(bool(k["eligible_by_binade_mask"] & (1 << i)) for k in rows) for i in range(3)]
    possible = [sum(1 << i in k["possible_masks"] for k in rows) for i in range(3)]
    mix = {str(m): sum(str(m) in {str(i) for i in k["minimal_veto_masks"]} and
                       m & k["eligible_by_binade_mask"] == m for k in rows)
           for m in (3,5,6,7)}
    counts = {
        "shared_rows": COUNT, "natural_z_words_in_binary": COUNT*len(GRID),
        "natural_rne_words_in_binary": len(buf)//4, "precheck_eligible": solo,
        "individually_not_vetoed_and_binade_eligible": possible,
        "strictly_joint_minimal_vetoes_on_eligible_lanes": mix,
        "all_certificate_counts_by_mask_before_binade_precheck":
            {m: sum(m in row["minimal_veto_masks"] for row in rows) for m in MASKS},
    }
    dump("screen.json", {"start":start,"end":stamp(),"wall_seconds":perf_counter()-wall,
          "freeze_sha256":digest((HERE/"FREEZE.md").read_bytes()),
          "screen_sha256":digest(Path(__file__).read_bytes()), "lane_names":NAMES,
          "natural_order": "row major, GRID order, lanes S+, S-, tanh magnitude (raw u32le)",
          "natural_grid_offsets": GRID, "raw_sha256":digest(buf), "gzip_sha256":digest(compressed),
          "quartets_count":len(QUARTETS), "midpoint_ticks_per_unit": 1 << Q,
          "counts":counts, "rows":rows})
    print(json.dumps(counts, indent=2))


if __name__ == "__main__":
    main()
