"""Same-word engineering budgets for central and fixed-output-binade routes."""

from collections import defaultdict
from hashlib import sha256
import gzip
import json
import math
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np

HERE = Path(__file__).resolve().parent
ZIP = HERE.parents[1] / "r05-resume/measurement/artifact-48755072668.zip"
ZIP_SHA = "23fca8599904704734047723a341e658d65b3854d9b1a923ad7e14457e43c1df"
REF = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
TARGETS = ("rv32im", "thumbv6m")
FUNCTIONS = ("exp", "sigmoid", "tanh")
GROUPS = ("typical", "wide", "uniform")
WEIGHTS = np.array([.55, .30, .05])
BITS = 1 << 23
SQRT2 = math.sqrt(2)


def strata(rows):
    ws, ns = zip(*rows, strict=True)
    out = []
    for w, count in zip(ws, ns, strict=True):
        e, sign, m = ((w >> 23) & 255), w >> 31, w & (BITS - 1)
        n = 64 if 96 <= e <= 134 else 4
        j = m // (BITS // n)
        if 0 < e < 255:
            lo = math.ldexp(1 + j/n, e-127)
            hi = math.ldexp(1 + (j+1)/n, e-127)
            s = (lo, hi)
        else:
            s = None
        out.append((e, sign, count, n, s))
    assert len(rows) == 6728 and len(set(ws)) == len(ws)
    return out


def density(fn, sign, a, b):
    def abs_mass(sd):
        k = sd * SQRT2
        return math.erfc(a/k) - math.erfc(b/k)
    if fn == "exp":
        return (0.9 if sign else 0.1) * abs_mass(3)
    return 0.5 * (0.8 * abs_mass(3) + 0.2 * abs_mass(1))


def measure(rows, f, interval):
    """Integrate public continuous weights and reuse the stratum's measured count."""
    weights = []
    for e, sign, n, grid_n, lr in rows:
        p = interval(f, sign)
        if lr is None:
            weights.append([0., 0., (1/(512*grid_n)) if p is None else 0.])
            continue
        a, b = lr
        g, h = (a, b) if p is None else (max(a, p[0]), min(b, p[1]))
        if g >= h:
            weights.append([0., 0., 0.])
            continue
        length = (h-g) / (b-a)
        weights.append([density(f, sign, g, h), length/(78*grid_n) if 96 <= e <= 134 else 0.,
                        length/(512*grid_n)])
    return np.array(weights)


def model(name, threshold):
    def inside(f, sign):
        if name == "central_all_three":
            return (2.**threshold, 16.)
        elif f == "exp":
            return (0., 0.)
        elif f == "sigmoid":
            if sign and name == "fixed_deficit":
                return (0., 0.)
            return (threshold, math.log((1<<25)-1))
        else:
            assert f == "tanh"
            return (max(threshold/2., math.log(3)/2.), math.log((1<<26)-1)/2.)
    return inside


def run():
    assert sha256(ZIP.read_bytes()).hexdigest() == ZIP_SHA
    lanes = defaultdict(list)
    with ZipFile(ZIP) as archive:
        compressed = archive.read("r05-public-portfolio.jsonl.gz")
        manifest = json.loads(archive.read("r05-public-portfolio.json"))
        comp = json.loads(archive.read("compare.json"))
        baseline = comp["champions"][REF]
    assert manifest["source_sha256"]["50"] == REF
    assert sha256(compressed).hexdigest() == manifest["raw_sha256"]
    assert comp["fingerprint"]["measurement"] == "2c8fd1f3a6711f0639685319fb25262b02bfecf4c6589c52cb58928270a46322"
    for line in gzip.decompress(compressed).splitlines():
        t, f, w, _out, costs = json.loads(line)
        lanes[t, f].append((int(w, 16), costs["50"]))

    ordered = [(t, f) for t in TARGETS for f in FUNCTIONS]
    rows = {p: strata(lanes[p]) for p in ordered}
    n = {p: np.array([r[2] for r in rows[p]], dtype=float) for p in ordered}
    w = {p: measure(rows[p], p[1], lambda f, s: None) for p in ordered}
    assert all(np.max(np.abs(x.sum(axis=0) - 1)) < 2e-12 for x in w.values())
    means = {p: n[p] @ w[p] for p in ordered}
    for t, f in ordered:
        assert max(abs(a-b) for a,b in zip(means[t,f],
               manifest["targets"][t]["lanes"][f]["per_source"]["50"], strict=True)) < 2e-11
    hard = {p: baseline["targets"][p[0]]["functions"][p[1]]["hard"] for p in ordered}

    def combine(changed, size):
        logs = []
        for p in ordered:
            x = changed[p]
            tail = math.log1p(max(0., hard[p]["p999"] - 20*x[0])/1e6) * .1
            logs.append(float(np.log(x)@WEIGHTS) + math.log(hard[p]["mean"])*.1 + tail)
        return math.exp(sum(logs)/6) * math.prod(
            (1+(baseline["bytes"][t]+size)/65536)**.25 for t in TARGETS)

    base = combine(means, 0)
    result = {
        "scope": "developer-word conditional mass model, not official S; hard is frozen summary only",
        "archive_sha256": ZIP_SHA, "public_src_sha256": REF,
        "baseline_projected": base,
        "baseline_dev_means": {"/".join(p): means[p].tolist() for p in ordered},
        "dev_group_order": GROUPS, "models": [],
    }
    shapes = [(f, z) for f in ("fixed_deficit", "deficit_plus_negative_normalization")
              for z in (1.125, 2., 3., 4., 5., 6., 8.)]
    shapes += [("central_all_three", z) for z in (-5., -3., -1., 0.)]
    for shape, lo in shapes:
        domain = model(shape, lo)
        selected = {p: measure(rows[p], p[1], domain) for p in ordered}
        pmass = {p: selected[p].sum(axis=0) for p in ordered}
        extra = {
            p: np.array([0. if not s or f != "sigmoid" or shape != "deficit_plus_negative_normalization"
                         else (4 if t == "rv32im" else 6)
                         for e, s, c, k, lr in rows[p]], dtype=float)
            for p in ordered for t, f in [p]
        }

        def ratio(k, oracle, size, outside, success=1.):
            changed = {}
            for p in ordered:
                # Charge the attempted front path to every in-domain word.
                # An unresolved word additionally executes the old complete path.
                delta = k + extra[p] - success*n[p]
                if oracle:
                    delta = np.minimum(0., delta)
                total = means[p] + delta @ selected[p]
                if outside and pmass[p].any():
                    total = total + outside * (1. - pmass[p])
                changed[p] = np.maximum(total, 1.)
            return combine(changed, size)/base

        def limit(oracle, size, outside):
            if ratio(1., oracle, size, outside) > .9:
                return None
            a,b = 1., 256.
            for _ in range(36):
                m = (a+b)/2
                if ratio(m, oracle, size, outside) <= .9:
                    a = m
                else:
                    b = m
            return a

        def min_success(k):
            if ratio(k, False, 8192, 2) > .9:
                return None
            a,b = 0., 1.
            for _ in range(36):
                m = (a+b)/2
                if ratio(k, False, 8192, 2, m) > .9:
                    a = m
                else:
                    b = m
            return b

        rows_s = {
            "ideal_1_no_dispatch_or_bytes": ratio(1., True, 0, 0),
            "ideal_12_no_dispatch_or_bytes": ratio(12., True, 0, 0),
            "max_cost_10pct_ideal_free_choose": limit(True, 0, 0),
            "max_cost_10pct_charge_8k_and_2_outside": limit(False, 8192, 2),
            "always_12_charge_8k_and_2_outside": ratio(12., False, 8192, 2),
            "min_uniform_success_10pct_charge_8k_and_2_outside": {
                str(k): min_success(k) for k in (8, 12, 16, 20, 24)
            },
        }
        result["models"].append({
            "shape": shape, "min_logistic_argument_or_unbiased_exponent": lo,
            "typ_wide_uniform_mass": {f: pmass[TARGETS[0], f].tolist() for f in FUNCTIONS},
            **rows_s,
        })
    return result


if __name__ == "__main__":
    d = run()
    Path(sys.argv[1]).write_bytes((json.dumps(d, indent=2) + "\n").encode("ascii"))
    for r in d["models"]:
        print(r["shape"], r["min_logistic_argument_or_unbiased_exponent"],
              round(100*r["ideal_1_no_dispatch_or_bytes"], 4),
              r["max_cost_10pct_ideal_free_choose"],
              r["max_cost_10pct_charge_8k_and_2_outside"])
