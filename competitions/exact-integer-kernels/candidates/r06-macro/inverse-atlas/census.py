"""Seed-free census of reusable integer inverse-threshold residual packets.

The primary data are ceil(binary32_word(inverse of the exact output midpoint)).
For an aligned packet of K+1 thresholds, grant its two exact endpoint words
for free and remove their integer chord. Identical residual vectors, including
across sign/scale/binade charts, can share one directly addressed packet.
"""
from collections import Counter
from decimal import Decimal, ROUND_CEILING, localcontext
from pathlib import Path
import hashlib
import json
import math
import time

import numpy as np

HERE = Path(__file__).resolve().parent
XLO, XHI = 0x3e800000, 0x41000000  # common y: .25 <= y < 8
U32 = np.uint32
WIDTH = (32, 256)
MOD = (1 << 64) - 1


def f32(w):
    return np.asarray(w, dtype=np.uint32).view(np.float32).astype(np.float64)


def word(x):
    return int(np.float32(x).view(np.uint32))


def forward_range(fn):
    y = f32([XLO, XHI])
    d = 1 / (1 + np.exp(y))
    out = d if fn == "sm" else (1 - d if fn == "sp" else 1 - 2*d)
    return tuple(sorted(map(word, out)))


def inverse_exact(fn, w):
    """Independently enclose the midpoint's real inverse using Decimal.ln.

    Binary32 output pairs on this domain are exactly represented by f32()
    and Decimal.from_float.  The divisions pre-ln are padded out by the
    final 1e-68 (over a billion context ULPs on the relevant ratio/ln range).
    """
    v = [Decimal.from_float(float(z)) for z in f32([w, w+1])]
    with localcontext() as c:
        c.prec = 80
        m = (v[0]+v[1])/2
        n, d = ((m, 1-m) if fn == "sp" else
                (1-m, m) if fn == "sm" else (1+m, 1-m))
        x = (n/d).ln()
        e = math.frexp(float(x))[1]-1
        b = Decimal(2)**e
        assert b < x < 2*b
        def threshold(y):
            r = (y/b-1)*(1 << 23)
            return ((e+127) << 23) + int(r.to_integral_value(rounding=ROUND_CEILING))
        a, b2 = threshold(x-Decimal("1e-68")), threshold(x+Decimal("1e-68"))
        assert a == b2
        return a


def batch(fn, a, b):
    w = np.arange(a, b, dtype=np.uint32)
    m = (f32(w)+f32(w+1))*0.5
    n, d = ((m, 1-m) if fn == "sp" else
            (1-m, m) if fn == "sm" else (1+m, 1-m))
    l = np.log(n/d)
    s, k = np.frexp(l)
    v = (s-0.5)*(1 << 24)
    base = (k+126).astype(np.int32) << 23
    t = base+np.ceil(v).astype(np.int32)
    near = np.flatnonzero(np.abs(v-np.rint(v)) < 2.**-17)
    for j in near:
        t[j] = inverse_exact(fn, int(w[j]))
    return t, len(near)


def mix(seed, k):
    # Fixed weighting for fingerprints, not for indexing by input. Collision
    # only *reduces* reported distinct counts: a conservative packet census.
    out = []
    for i in range(k-1):
        x = (seed+i*0x9e3779b97f4a7c15)&MOD
        x = ((x^(x >> 30))*0xbf58476d1ce4e5b9)&MOD
        x = ((x^(x >> 27))*0x94d049bb133111eb)&MOD
        out.append(x^(x >> 31))
    return np.array(out, dtype=np.uint64)


def packets(t, k):
    n = (len(t)-1)//k
    if n <= 0:
        return np.empty(0, dtype=np.uint64), np.empty(0, dtype=np.uint64), []
    # Array entries are exact integer words, not fractional output samples.
    u = t[:n*k].reshape(n, k)
    a = u[:, :1]
    b = t[k:n*k+1:k,None]
    chord = a+(b-a)*np.arange(1,k, dtype=np.int32)//k
    res = u[:, 1:]-chord
    assert res.min() >= -32768 and res.max() < 32768
    fp = np.asarray(res, dtype=np.uint64)@mix(0x538ac4f37fa2c88d,k)
    fp2 = np.asarray(res, dtype=np.uint64)@mix(0x68e290a162de8435,k)
    perm = (fp ^ (fp2 >> 1))
    return perm, fp2, [int(res.min()), int(res.max())]


def main():
    start = time.monotonic()
    report = dict(scope="sp, sm: .25<=abs(x)<8; tanh: .125<=abs(x)<4",
                  complete_packets_only=True, reference="binary32 midpoint -> real inverse -> next word",
                  numpy=np.__version__, charts={})
    combined = {k: [] for k in WIDTH}
    samples = set()
    witnesses = {}
    for fn in ("sp", "sm", "tm"):
        lo, hi = forward_range(fn)
        assert lo < hi
        per = {k: [] for k in WIDTH}
        extrema = {k: [0, 0] for k in WIDTH}
        # Window boundaries, even when shortened, are not costed against the
        # candidate. No same-packet metadata from out-of-domain thresholds.
        charts, nr, transitions, collide, cross = [], 0, 0, 0, 0
        for a in range(lo, hi, 1 << 18):
            b = min(a+(1 << 18),hi)
            t, n = batch(fn,a,b)
            w = np.arange(a,b,dtype=np.uint32)
            take = (t > XLO)&(t < XHI)
            t,w = (t[take],w[take]) if fn != "sm" else (t[take][::-1], w[take][::-1])
            if not len(t):
                continue
            assert np.all(np.diff(t) >= 0)
            transitions += len(t)
            nr += n
            collide += int((np.diff(t)==0).sum())
            cross += int(((t[1:]>>23)!=(t[:-1]>>23)).sum())
            for j in np.linspace(0,len(t)-1,min(7,len(t)),dtype=np.int32):
                samples.add((fn, int(w[j]), int(t[j])))
            for k in WIDTH:
                aa, bb, limits = packets(t, k)
                if len(aa):
                    per[k].append(np.rec.fromarrays((aa, bb), names="h,i"))
                    extrema[k] = [min(extrema[k][0],limits[0]), max(extrema[k][1],limits[1])]
            # Same endpoint secant rise with different exact integer
            # threshold sequences. A literal small obstruction, stored for
            # independent exact-c checks rather than relying on hashes.
            if fn not in witnesses and len(t)>512:
                for k in WIDTH[:1]:
                    u = t[:(len(t)-1)//k*k].reshape(-1,k)
                    starts = u[:,0]
                    ends = t[k:len(starts)*k+1:k]
                    seen = {}
                    for j, rise in enumerate(ends-starts):
                        i = seen.setdefault(int(rise),j)
                        v1,v2 = u[i]-starts[i],u[j]-starts[j]
                        diff = np.flatnonzero(v1!=v2)
                        if len(diff):
                            q = int(diff[0])
                            ix = [i*k,i*k+q,(i+1)*k,j*k,j*k+q,(j+1)*k]
                            witnesses[fn] = dict(packet_intervals=k, equal_rise=int(rise),
                                difference_at=q, packets=[[int(w[h]),int(t[h])] for h in ix])
                            samples.update((fn,int(w[h]),int(t[h])) for h in ix)
                            break
            charts.append([int(w[0]),int(w[-1]),int(t[0]),int(t[-1])])
        record = dict(midpoints=transitions, decimal_rechecks=nr,
                      adjacent_integer_collisions=collide, input_binade_crossings=cross,
                      packets={})
        for k in WIDTH:
            x = np.concatenate(per[k])
            combined[k].append(x)
            h, n = np.unique(x, return_counts=True)
            record["packets"][k] = dict(packets=len(x), distinct_at_least=len(h),
                residual_range=extrema[k], repeats_within_chart=len(x)-len(h),
                largest_observed_dictionary_group=int(n.max()))
        report["charts"][fn] = record
    report["pool"] = {}
    for k, recs in combined.items():
        x = np.concatenate(recs)
        h,n = np.unique(x,return_counts=True)
        maxkey = int(len(h)-1).bit_length()
        report["pool"][k] = dict(packets=len(x), distinct_at_least=len(h),
            pooled_saving_beyond_separate=sum(len(np.unique(r)) for r in recs)-len(h),
            largest_observed_dictionary_group=int(n.max()),
            fixed_width_selector_bytes=(len(x)*maxkey+7)//8,
            ideal_selectors_bits_shannon_estimate=float(-np.sum(n*np.log2(n/len(x)))),
            counterfactual_one_bit_per_packet_bytes=(len(x)+7)//8,
            literal_dictionary_at_one_bit_per_entry_bytes=(len(h)*(k-1)+7)//8)
    report["witnesses"] = witnesses
    report["wall_seconds"] = time.monotonic()-start
    fn = HERE/"census-receipt.json"
    fn.write_text(json.dumps(report,indent=2)+"\n",encoding="ascii")
    s = HERE/"census-boundaries.json"
    s.write_text(json.dumps(sorted(samples),separators=(",",":"))+"\n",encoding="ascii")
    print(json.dumps(report,indent=2))
    print("boundary_sha256",hashlib.sha256(s.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
