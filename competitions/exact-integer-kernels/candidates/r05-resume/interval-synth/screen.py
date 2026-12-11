"""Try exact-output rounding intervals for new short integer expressions.

Probe u,v features that contain cross-bit boundary effects (not affine
shifted operands alone). Optimize A*u+B*v+C+sign*u*v/2**q against the
*output word's rounding interval*, rather than a norm from real exp/tanh.
This is only an optimistic numerical pilot until integer fits are certified.
"""

import argparse
import ctypes
import hashlib
import itertools
import json
import os
from pathlib import Path
import subprocess
import tempfile

import numpy as np


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
PARENT = HERE.parents[1]/"r03-90m/analysis/public-champion-50.c"
HEADER = ROOT/".runtime/eik-r01/eik.h"
PARENT_SHA = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
HEADER_SHA = "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
CELL_BITS = 14
WIDTH = 1 << CELL_BITS
TILES = (5, 21, 65, 139, 203, 269, 367, 471)
TESTS = (("exp", 1, 0), ("exp", 0, 0), ("sigmoid", 0, 0),
         ("sigmoid", 1, 0), ("tanh", 0, -1))
S = 256


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def ref(lib, fn, sign, expo, tile, phase):
    start = (sign << 31) | ((expo+127) << 23) | tile*WIDTH
    stride = WIDTH//S
    t = np.arange(S, dtype=np.int64) * stride
    t += (np.arange(S, dtype=np.int64)*0x688d + 13*tile + phase) & (stride-1)
    w = (start+t).astype(np.uint32)
    y = np.empty_like(w)
    lib.batch(("exp", "sigmoid", "tanh").index(fn), w.ctypes.data, y.ctypes.data, len(w))
    return t, y.astype(np.int64)


def features(w):
    t = w - WIDTH//2
    yield ("plain", t, t)
    for k in (1, 2, 3, 4, 5, 6, 8):
        # The XOR toggles a block of the shifted low operand. Differing
        # carry offsets and a folding term expose additional residue shapes.
        for mask in (1, 3, 7, 15):
            s = ((w >> k) ^ mask) - (WIDTH//2 >> k)
            yield (f"shift{ k }-xor{mask}", t, s)
        for b in (1, 2, 3):
            yield (f"shift{k}-fold{b}", t, (t >> k) + ((w >> (k+b)) & 1))
        for bit in (k, k+2):
            u = (w ^ (1 << bit)) - WIDTH//2
            yield (f"flip{bit}-shift{k}", u, t >> k)


def split_polytope(matrix, z, limit=0.50001):
    """Small dimensional cutting-plane feasibility with NumPy only.

    Start with two parallel planes for each independent seed row. This
    bounds the reduced coefficient space. Insert violated constraints;
    enumerate vertices of the current (small) outer polytope. Numerical
    screening, not a Farkas certificate. 'limit' is reported separately.
    """
    _, singular, v = np.linalg.svd(matrix, full_matrices=False)
    rank = int(np.count_nonzero(singular > singular[0]*1e-12))
    basis = v[:rank].T
    rows = matrix@basis
    chosen = []
    rem = rows.copy()
    for _ in range(rank):
        i = int(np.argmax(np.linalg.norm(rem, axis=1)))
        chosen.append(i)
        d = rem[i] / np.linalg.norm(rem[i])
        rem -= (rem@d)[:, None] * d
    active = set(chosen)
    for _ in range(16):
        sel = np.array(sorted(active))
        a = np.vstack((rows[sel], -rows[sel]))
        b = np.r_[z[sel]+limit, -z[sel]+limit]
        combo = np.array(list(itertools.combinations(range(len(a)), rank)))
        systems = a[combo]
        valid = np.abs(np.linalg.det(systems)) > 1e-10
        if not valid.any():
            return "inconclusive", None, None
        vertices = np.linalg.solve(systems[valid], b[combo[valid]][..., None])[..., 0]
        live = np.max(vertices@a.T-b[None, :], axis=1) < 1e-7
        if not live.any():
            return "outside", None, None
        vertices = vertices[live]
        all_error = np.abs(vertices@rows.T - z)
        i = int(np.argmin(all_error.max(axis=1)))
        err = all_error[i]
        if err.max() <= limit + 1e-7:
            return "fit", basis@vertices[i], float(err.max())
        active.add(int(np.argmax(err)))
    return "inconclusive", None, None


def pilot(t, actual):
    y0 = int(actual[0])
    y = actual - y0
    best = None
    explored = lp = incomplete = 0
    for label, u, v in features(t):
        terms = np.column_stack((u/8192, v/8192, np.ones(len(u))))
        product = u*v
        # The least-squares optimum lower-bounds the L-infinity optimum.
        # Residuals are an exploratory double calculation, not a certificate.
        inv = np.linalg.pinv(terms)
        for q in range(13, 27):
            denominator = 1 << q
            for sign in (1, -1):
                z = y - sign*product/denominator
                coeff = inv@z
                rms = float(np.linalg.norm(terms@coeff-z)/np.sqrt(len(z)))
                explored += 1
                if rms > 0.505:
                    continue
                lp += 1
                state, x, error = split_polytope(terms, z)
                if state == "inconclusive":
                    incomplete += 1
                if state != "fit":
                    continue
                if best is None or error < best["lp_max_error"]:
                    best = {
                        "kind": label, "q": q, "sign": sign, "lp_max_error": error,
                        "near_integer_guess": [
                            int(round(float(x[0])*denominator/8192)),
                            int(round(float(x[1])*denominator/8192)),
                            int(round((float(x[2])+0.5)*denominator)), y0,
                        ],
                    }
    return explored, lp, incomplete, best


def proof_word(t, y, choice):
    """Test one fixed integer choice: all comparisons below are exact integers."""
    features_for_word = {label: (u, v) for label, u, v in features(t)}
    u, v = features_for_word[choice["kind"]]
    a, b, c, out = choice["near_integer_guess"]
    sign, q = choice["sign"], choice["q"]
    us, vs = [int(i) for i in u], [int(i) for i in v]
    value = [a*i + b*j + sign*i*j + c for i, j in zip(us, vs, strict=True)]
    z = [out+(i >> q) for i in value]
    constant = c-sign*a*b
    return {
        "words": len(y), "matches": sum(i == int(j) for i, j in zip(z, y, strict=True)),
        "fits_one_signed_mul_plus_bias_in_i32": bool(
            -(1 << 31) <= min(value) <= max(value) < (1 << 31)
            and -(1 << 31) <= constant < (1 << 31)
            and max(abs(i+sign*b) for i in us)*max(abs(sign*j+a) for j in vs) < (1 << 31)
        ),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    assert digest(PARENT) == PARENT_SHA and digest(HEADER) == HEADER_SHA
    with tempfile.TemporaryDirectory(prefix="eik-r05-interval-", dir=ROOT/".runtime") as td:
        out = Path(td)/("ref.dll" if os.name == "nt" else "libref.so")
        cc = os.environ.get("CC", "gcc")
        subprocess.run([cc, "-O2", "-std=c11", "-shared", "-DEIK_SEL=0",
                        "-include", str(HEADER), str(PARENT),
                        str(HERE.parent/"shift-screen/batch.c"), "-o", str(out)], check=True)
        lib = ctypes.CDLL(str(out))
        try:
            lib.batch.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint32]
            lib.batch.restype = None
            report = []
            for fn, sign, exp in TESTS:
                for tile in TILES:
                    t, y = ref(lib, fn, sign, exp, tile, 0)
                    tried, lp, incomplete, best = pilot(t, y)
                    second = ref(lib, fn, sign, exp, tile, 31)
                    result = proof_word(*second, best) if best else None
                    report.append({
                        "function": fn, "sign": sign, "exponent": exp, "tile": tile,
                        "shapes": tried, "lp_passes_called": lp, "lp_inconclusive": incomplete,
                        "best": best, "independent_grid": result,
                    })
                print(fn, sign, exp, "pilot LP fits",
                      sum(row["best"] is not None for row in report[-len(TILES):]), flush=True)
        finally:
            if os.name == "nt":
                import _ctypes
                _ctypes.FreeLibrary(lib._handle)
    receipt = {
        "scope": "optimistic double LP on synthetic, unscored words; "
                 "exact checks only for one rounded coefficient guess on independent diagnostic words",
        "reference_sha256": PARENT_SHA, "rows": report, "seed": None,
    }
    args.out.write_text(json.dumps(receipt, indent=2)+"\n", encoding="ascii", newline="\n")


if __name__ == "__main__":
    main()
