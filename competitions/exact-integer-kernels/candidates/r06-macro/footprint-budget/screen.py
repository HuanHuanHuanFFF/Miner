"""Conditional Pareto budget for replacing the *whole* EIK entry, not overlaying #50."""

from hashlib import sha256
import json
import math
from pathlib import Path
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ARC = HERE.parents[1] / "r05-resume/measurement/artifact-48762547013.zip"
ARC_SHA = "afbbc984892b216edc5cbed46bb5ecb50228f97b14aeea25028e30b74a7dc461"
REF = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
ISA = ("rv32im", "thumbv6m")
FN = ("exp", "sigmoid", "tanh")
WT = {"typical": .55, "wide": .30, "hard": .10, "uniform": .05}
GOAL_RATIO = .90


def main():
    assert sha256(ARC.read_bytes()).hexdigest() == ARC_SHA
    with ZipFile(ARC) as arc:
        b = json.loads(arc.read("family/address-compare.json"))["champions"][REF]
    bytes0 = [b["bytes"][t] for t in ISA]
    stats = {(t, f): b["targets"][t]["functions"][f] for t in ISA for f in FN}

    def cost(new_bytes, tw_scale, hard_misses=0, miss_cost=0):
        logscore = 0.
        for lane in stats.values():
            avg = {k: x["mean"] for k, x in lane.items()}
            avg["typical"] = max(1., avg["typical"] * tw_scale)
            avg["wide"] = max(1., avg["wide"] * tw_scale)
            assert lane["hard"]["n"] == 300
            avg["hard"] += hard_misses * miss_cost / lane["hard"]["n"]
            tail = lane["hard"]["p999"] + (miss_cost if hard_misses else 0)
            logscore += sum(a * math.log(avg[g]) for g, a in WT.items())
            logscore += .1 * math.log1p(max(0., tail - 20*avg["typical"])/1e6)
        return math.exp(logscore / 6) * math.prod((1+n/65536)**.25 for n in new_bytes)

    old = cost(bytes0, 1.)
    assert abs(old - b["scores"]["overall"]["S"]) < 1e-10
    geom_bytes = math.sqrt(math.prod(1+n/65536 for n in bytes0))
    rows = []
    for size in (2048, 4096, 8192, 12288, 16384, 20480, 28672):
        raw = math.sqrt((1+size/65536)/geom_bytes)
        a, d = .05, 2.
        for _ in range(50):
            m = (a + d)/2
            if cost([size, size], m)/old <= GOAL_RATIO:
                a = m
            else:
                d = m
        rows.append({
            "total_linked_code_plus_tables_each_target": size,
            "same_instruction_distribution_score_ratio": raw,
            "maximum_typical_and_wide_group_factor_hard_uniform_held": a,
            "example_score_ratios_one_extra_full_fallback_per_hard_lane": {
                str(k): cost([size, size], 0.85, 1, k)/old for k in (128, 512, 100_000)
            },
        })
    result = {
        "scope": "algebraic conditional budget vs public #50, no scored words, can neither promote nor verify a candidate",
        "fixed_report_arc_sha256": ARC_SHA, "base_src_sha256": REF,
        "base_total_linked_bytes": dict(zip(ISA, bytes0, strict=True)),
        "base_overall": old,
        "same_instruction_target_symmetric_bytes_at_10pct_ratio":
            65536*(GOAL_RATIO**2*geom_bytes-1),
        "scenarios": rows,
        "fallback_samples": "case starts at 0.85x Typical and Wide, adds the stated cost to one call per each of six 300-word hard groups; p999 modeled as old p999 plus the fallback cost; no uniform change",
    }
    Path(sys.argv[1]).write_bytes((json.dumps(result, indent=2) + "\n").encode("ascii"))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
