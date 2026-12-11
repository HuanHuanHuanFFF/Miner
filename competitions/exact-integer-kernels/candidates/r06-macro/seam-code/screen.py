"""Global physical window. Necessary tests only; no score/Hard/confirmation input."""
import gzip
from hashlib import sha256
from importlib import util
import json
import os
from pathlib import Path
import struct
import sys
from zipfile import ZipFile

os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np

HERE = Path(__file__).resolve().parent
PINS = {
    "cold-engine/model.py": "15ee6ab70406d9e7b57ea46f52aa3c7a019c4d5251fc85e6d9473343cdf22645",
    "astra-front/audit.py": "15d1f3f9ae1c987d602d2b617cc7e02619e81d78474d385220228fa9cd406779",
    "central-budget/screen.py": "aa275c653fbbf93dbae82e57238cb63612eecc4dd77358756fb59b6e1543260a",
    "footprint-budget/result.json": "839eb3161125cfdddd604e1a2cef224382dcb1ed1a1ffb3c872472e23ae61bf8",
    "seam-code/PLAN.md": "2d8dc93325283e14cd3416f2ebabf7c90150148e51eb17528c56f4007961425c"
}


def sha(x):
    return sha256(x).hexdigest()


def load(path):
    p = HERE.parent/path
    assert sha(p.read_bytes()) == PINS[path], p
    if p.suffix == ".json":
        return json.loads(p.read_bytes())
    s = util.spec_from_file_location(p.stem, p)
    m = util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


R = load("astra-front/audit.py")
E = load("cold-engine/model.py")
E.HERE = HERE  # oracle's TemporaryDirectory here; E.KIT is independently pinned.
M = load("central-budget/screen.py")
SIZES = load("footprint-budget/result.json")["base_total_linked_bytes"]
assert sha((HERE/"PLAN.md").read_bytes()) == PINS["seam-code/PLAN.md"]
U, S, FIRST, N, ROWS = 1 << 32, 1 << 31, 0x3d000000, 1 << 20, 59
D, H, V = 1 << 16, 1 << 10, 256
LANES = ("exp+", "exp-", "sigmoid+", "sigmoid-", "tanh")
T = bytes(max(0, i.bit_length()-1) for i in range(256))


def decode(p, q):
    assert 0 <= p < U
    k = T[p >> 24]
    return ((150-q+k) << 23) + (((p >> k) + 1) >> 1)


def cell(r, q):
    l, m, h = (R.dyadic(i) << q for i in (r-1, r, r+1))
    a, z = (l+m)//(2*R.ONE), (m+h)//(2*R.ONE)-1
    assert (l+m) % (2*R.ONE) == (m+h) % (2*R.ONE) == 0
    assert 1 << 24 < a <= z < U-1
    assert decode(a-1, q) == r-1 and decode(a, q) == r
    assert decode(z, q) == r and decode(z+1, q) == r+1
    return a, z


def knot(g, a, q):
    x, y = R.bounds(a)
    u = R.ONE
    if g == 0:
        l, d, h, f = x, u, y, u
    elif g == 1:
        l, d, h, f = u, y, u, x
    elif g == 2:
        l, d, h, f = x, u+x, y, u+y
    elif g == 3:
        l, d, h, f = u, u+y, u, u+x
    else:
        l, d, h, f = x*x-u*u, x*x+u*u, y*y-u*u, y*y+u*u
    b = ((l*V) << q)//d
    assert b == ((h*V) << q)//f and 1 << 24 < b//V < U
    return b


def gap(lo, hi, mod):
    """Smallest distance to 0 modulo mod of an integer interval."""
    return max(0, min(lo % mod, (-hi) % mod)) if -((-lo)//mod) > hi//mod else 0


def cap(cells, poly):
    # Interval of a first or second difference. All terms modulo 2^32.
    m = len(cells)
    best = (-1,)
    for i in range(m):
        for j in range(i+1, m):
            a, b = cells[i]
            c, d = cells[j]
            if poly:
                k = 2*j-i
                if k >= m:
                    break
                l, h = cells[k]
                r = gap(a+l-2*d, b+h-2*c, U)
            else:
                r = gap(a-d, b-c, U)
            best = max(best, (r, i, j))
    s = max(s for s in range(32) if best[0] <= (1+poly)*((U >> s)-1))
    return s, *best


def aligned(cells, s):
    # Test each of the 16 possible aligned center locations. Exact inverse cells.
    live = 0
    for c in range(16):
        for h in range(max(16, s+1), 20):
            mod = 1 << (h-s)
            g = 1 << (h-16)
            v = cells[c % g::g]
            if any(gap(a-d, b-f, mod) for a, b in v for f, d in v):
                break
        else:
            live |= 1 << c
    return live


def arbitrary(knots, err, s):
    """All integer phases c, union over all s'<=s. err is in scaled VH units."""
    # Rounding the interpolation outward only. vector indices and integer
    # deltas are below 2^52; modular tests use int64, never floating point.
    scale = V*H
    live, levels = None, []
    for h in range(16, 20):
        d = 1 << h
        mod = (1 << max(0, h-s))*scale
        if 2*err >= mod//2:
            assert live is None
            levels.append(d)
            continue
        if live is None:
            live = np.arange(d, dtype=np.int64)
        else:
            live = np.concatenate((live, live + d//2))
        for j in range(d, N, d):
            t = j//H
            delta = knots[t:]-knots[:-t]
            i, r = live >> 10, live & (H-1)
            a = delta[i]*(H-r) + delta[i+1]*r
            dist = np.abs(((a+mod//2) & (mod-1))-mod//2)
            live = live[dist <= 2*err]
            if not len(live):
                break
        levels.append(len(live))
        if not len(live):
            break
    return levels


def tests(ref):
    raw = bytearray()
    all_rows = []
    for j in range(ROWS):
        start = FIRST+j*N
        e = (start >> 23)-127
        for g, name in enumerate(LANES):
            q = 24 if not g else 32
            w = start | ((g & 1) << 31)
            f = g//2
            k = np.array([knot(g, a, q) for a in range(start, start+N+1, H)], dtype=np.int64)
            ranks = []
            for i in range(17):
                x = w+i*D
                r = ref[f](x)
                R.verify(M.FUNCTIONS[f], x, r)
                assert decode(int(k[i*D//H])//V, q) == r
                ranks.append(r)
            raw += struct.pack("<17I", *ranks)
            cells = [cell(r, q) for r in ranks[:-1]]
            # Continuous F=2^q |y| monotone. |F''(x)| <= F for exp/sigmoid,
            # <=2F for tanh. Right endpoint is used only as an interpolation anchor.
            peak = (max(int(k[0]), int(k[-1]))//V)+1
            ulp = 1 << (q + (max(ranks) >> 23)-127-23)
            assert ulp <= 256
            denom = 8 << (2*(23-e))
            err = (V*ulp+1)*H + (peak*(1+(g==4))*H**3*V+denom-1)//denom
            row = {"lane":name, "base":f"{w:08x}", "seam":bool((int(k[0])//V).bit_length()
                    != (int(k[-1])//V).bit_length()), "ulp":ulp, "peak":peak, "err":err}
            for poly, key in enumerate(("A", "P")):
                s, d, a, b = cap(cells, poly)
                mask = aligned(cells, s)
                counts = arbitrary(k, err, s)
                if not counts[-1]:
                    assert mask == 0
                row[key] = {"smax":s, "gap":d, "ij":[a,b],
                            "aligned":f"{mask:04x}", "phases":counts}
            all_rows.append(row)
    return bytes(raw), all_rows


def costs(rows):
    with ZipFile(M.ZIP) as z:
        compressed = z.read("r05-public-portfolio.jsonl.gz")
        manifest = json.loads(z.read("r05-public-portfolio.json"))
    assert manifest["source_sha256"]["50"] == M.REF
    assert sha(compressed) == manifest["raw_sha256"]
    lanes = {(t,f):[] for t in M.TARGETS for f in M.FUNCTIONS}
    for s in gzip.decompress(compressed).splitlines():
        t,f,w,_,c = json.loads(s)
        if (t,f) in lanes:
            lanes[t,f].append((int(w,16), c["50"]))
    data = {}
    for (t,f), lane in lanes.items():
        weights = M.measure(M.strata(lane), f, lambda *_:None)
        price = np.asarray([p for _,p in lane], dtype=float)
        assert np.max(np.abs(weights.sum(axis=0)-1)) < 2e-12
        assert np.max(np.abs(price @ weights -
            manifest["targets"][t]["lanes"][f]["per_source"]["50"])) < 2e-11
        data[t,f] = weights, price
    def assess(flags):
        tally = {}
        masses = {}
        for (t,f),lane in lanes.items():
            w,p = data[t,f]
            hit, inside = [], []
            for word,_ in lane:
                j = (word % S-FIRST)//N
                g = min(4, M.FUNCTIONS.index(f)*2 + word//S)
                inside.append(0 <= j < ROWS)
                hit.append(inside[-1] and flags[j*5+g])
            hit, inside = np.array(hit), np.array(inside)
            masses[f] = float(hit @ w[:,0])
            probe = (12,6) if t == "rv32im" else (15,9)
            size = 4368 + (648 if t == "rv32im" else 384)
            exit_price = np.where(inside, probe[0], probe[1])
            variants = {
                "free_hit_free_miss_8K": (np.where(hit,0.,p), 8192),
                "27_best_free_miss_8K": (np.where(hit,np.minimum(p,27.),p), 8192),
                "27_routed_probe_only": (np.where(hit,27.,p+exit_price), size),
                "27_routed_plus_old": (np.where(hit,27.,p+exit_price), SIZES[t]+size)
            }
            for key,(new,n) in variants.items():
                val = float(np.log((new @ w)/(p @ w)) @ M.WEIGHTS)
                val += 0.5*np.log((65536+n)/(65536+SIZES[t]))
                tally[key] = tally.get(key,0.) + float(val)/6
        return dict(masses=masses, ratios={k:float(np.exp(x)) for k,x in tally.items()})
    out = {"portfolio":sha(compressed), "base_total":SIZES,
           "all":assess([True]*len(rows))}
    for key in ("A","P"):
        for aligned_only in (True, False):
            flag = [bool(int(r[key]["aligned"],16) if aligned_only else
                         r[key]["phases"][-1]) for r in rows]
            res = assess(flag)
            res["veto_by_lane"] = {n:sum(not b for r,b in zip(rows,flag) if r["lane"]==n)
                                   for n in LANES}
            res["veto_total"] = len(rows)-sum(flag)
            res["veto_seam"] = sum(not b for r,b in zip(rows,flag) if r["seam"])
            out[key+("_aligned" if aligned_only else "_any")] = res
    return out


def main():
    with E.oracle() as ref:
        raw, rows = tests(ref)
    info = {"pins":PINS, "exact":E.REF, "script":sha(Path(__file__).read_bytes()),
            "raw_sha256":sha(raw), "exact_c_calls":len(raw)//4,
            "anchors":len(rows)*(N//H+1), "seams":sum(r["seam"] for r in rows),
            "cost":costs(rows), "rows":rows}
    out = json.dumps(info,separators=(",",":")).encode()+b"\n"
    for f,b in (("rows.json",out), ("raw.u32le",raw)):
        if "--emit" in sys.argv:
            (HERE/f).write_bytes(b)
        else:
            assert b == (HERE/f).read_bytes()
    print(info["exact_c_calls"], info["anchors"], info["seams"])
    print(json.dumps(info["cost"],indent=2))


if __name__ == "__main__":
    main()
