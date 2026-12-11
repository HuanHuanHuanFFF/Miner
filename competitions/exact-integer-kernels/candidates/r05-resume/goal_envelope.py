"""How much coverage would a new three-kernel representation need?

An optimistic design envelope, not an evaluator: assumes the stated cost
for every accepted word, ignores placement/dispatch overhead on fallbacks,
and sets all hard-tail factors to one. Never read individual scored inputs.
"""

import argparse
import json
import math
from pathlib import Path
import zipfile


GOAL = 6.557081889669365
TARGETS = ("rv32im", "thumbv6m")
FUNCTIONS = ("sigmoid", "tanh", "exp")
WEIGHTS = {"typical": 0.55, "wide": 0.30, "hard": 0.10, "uniform": 0.05}
HERE = Path(__file__).resolve().parent
BASELINE = HERE.parent / "r04-4h/measurement/artifact-48650059488.zip"
EXPECTED_INPUT_SHA = "6c2fd53a155205bf43ecf890dcf6cdd85fa44e00913977f89ec76251407da026"


def read_means(path):
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist() if n.rsplit("/", 1)[-1] == "compare.json"]
        assert len(names) == 1
        report = json.loads(z.read(names[0]))
    measure = report["measure"]
    assert measure["verdict"] == "passed" and measure["inputs_sha256"] == EXPECTED_INPUT_SHA
    assert abs(measure["scores"]["overall"]["S"] - 33.863913005465704) < 1e-10
    return {
        (target, fn, group): measure["targets"][target]["functions"][fn][group]["mean"]
        for target in TARGETS for fn in FUNCTIONS for group in WEIGHTS
    }


def score(means, hot, f, size):
    logs = []
    for (target, fn, group), slow in means.items():
        p = f.get((target, fn, group), f.get(group, f.get("*", 1.0)))
        assert 0 <= p <= 1 and 0 < slow
        new = hot.get((target, fn, group), hot[group])
        assert 0 < new <= slow
        logs.append(WEIGHTS[group] * math.log(p * new + (1 - p) * slow) / 6)
    return math.exp(sum(logs)) * math.prod((1 + n / 65536) ** 0.25 for n in size)


def minimum_hit(means, hot, size, vary):
    full = score(means, hot, vary(1.0), size)
    if full >= GOAL:
        return None
    lo, hi = 0.0, 1.0
    for _ in range(55):
        mid = (lo + hi) / 2
        if score(means, hot, vary(mid), size) < GOAL:
            hi = mid
        else:
            lo = mid
    return hi


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--baseline", type=Path, default=BASELINE)
    p.add_argument("--size", type=int, nargs="+", default=[0, 4096, 8192, 16384])
    args = p.parse_args()
    means = read_means(args.baseline)
    proposals = {
        "six-instruction typical, light wide": (6, 4, 6, 3),
        "eight-instruction typical, light wide": (8, 4, 8, 3),
        "ten-instruction typical, very light wide": (10, 3, 8, 3),
        "ten-instruction typical, four-wide": (10, 4, 10, 3),
        "twelve-instruction typical, best-case other groups": (12, 3, 5, 2),
    }
    rows = []
    for name, values in proposals.items():
        hot = dict(zip(WEIGHTS, values, strict=True))
        for n in args.size:
            assert 0 <= n <= 65536
            size = [n, n]
            rows.append({
                "design": name,
                "direct_costs": hot, "code_and_table_bytes_per_target": n,
                "all_calls_fast_S": score(means, hot, {}, size),
                "minimum_fast_fraction_all_groups_uniform": minimum_hit(
                    means, hot, size, lambda h: {"*": h}
                ),
                "minimum_fast_fraction_typical_only_when_other_groups_always_fast": minimum_hit(
                    means, hot, size, lambda h: {"typical": h}
                ),
                "minimum_fast_fraction_wide_only_when_other_groups_always_fast": minimum_hit(
                    means, hot, size, lambda h: {"wide": h}
                ),
            })
    asymmetric = []
    for rv_cost, thumb_cost, size in (
        ((4, 2, 6, 2), (10, 5, 9, 4), (8192, 8192)),
        ((6, 3, 6, 2), (12, 5, 9, 4), (4096, 8192)),
        ((7, 4, 8, 3), (9, 4, 8, 3), (4096, 8192)),
    ):
        hot = dict(zip(WEIGHTS, rv_cost, strict=True))
        hot.update({
            ("thumbv6m", fn, group): cost for fn in FUNCTIONS
            for group, cost in zip(WEIGHTS, thumb_cost, strict=True)
        })
        asymmetric.append({
            "cost_order": list(WEIGHTS),
            "rv32im": rv_cost, "thumbv6m": thumb_cost, "bytes": size,
            "all_calls_fast_S": score(means, hot, {}, size),
            "minimum_fast_fraction_all_groups_uniform": minimum_hit(
                means, hot, size, lambda h: {"*": h}
            ),
        })
    print(json.dumps({
        "goal_strictly_below": GOAL,
        "meaning": "null means unattainable even at 100% within that optimistic cost model; not a universal lower bound",
        "rows": rows,
        "asymmetric_budget_examples": asymmetric,
    }, indent=2))


if __name__ == "__main__":
    main()
