"""Replay score budgets from two same-input official compare.json files."""

import argparse
import hashlib
import json
import math
from pathlib import Path


TARGETS = ("rv32im", "thumbv6m")
FUNCTIONS = ("sigmoid", "tanh", "exp")
GROUPS = {"typical": 0.55, "wide": 0.30, "hard": 0.10, "uniform": 0.05}
GOAL = 6.557081889669365


def load(path):
    raw = path.read_bytes()
    report = json.loads(raw)
    measure = report["measure"]
    assert measure["verdict"] == "passed"
    assert measure["sampled"]
    return report, hashlib.sha256(raw).hexdigest()


def geometric(values):
    return math.exp(sum(map(math.log, values)) / len(values))


def board_budget(base, candidate, target):
    left, right = [
        run["measure"]["scores"][target] for run in (base, candidate)
    ]
    left_exp, right_exp = [
        run["measure"]["targets"][target]["functions"]["exp"]
        for run in (base, candidate)
    ]
    functions = left["functions"]
    effective = {
        fn: functions[fn]["geo_mean_instr"] * functions[fn]["tail_factor"]
        for fn in FUNCTIONS
    }
    return {
        "base": left["S"],
        "candidate": right["S"],
        "code_and_table_bytes": [left["bytes"], right["bytes"]],
        "base_function_means_including_tail_factor": effective,
        "exp_groups_mean_base_candidate": {
            group: [left_exp[group]["mean"], right_exp[group]["mean"]] for group in GROUPS
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    baseline, base_hash = load(args.baseline)
    candidate, candidate_hash = load(args.candidate)
    bm, cm = (run["measure"] for run in (baseline, candidate))
    assert baseline["seed"] == candidate["seed"]
    assert bm["inputs_sha256"] == cm["inputs_sha256"]
    assert bm["fingerprint"] == cm["fingerprint"]
    for board in (*TARGETS, "overall"):
        assert math.isclose(
            candidate["decision"]["boards"][board]["champion_S"],
            bm["scores"][board]["S"],
            rel_tol=1e-12,
        )
    boards = {target: board_budget(baseline, candidate, target) for target in TARGETS}
    cost = {
        fn: geometric(
            [boards[target]["base_function_means_including_tail_factor"][fn] for target in TARGETS]
        )
        for fn in FUNCTIONS
    }
    alternatives = {}
    for size in (0, 8192, 16384):
        budget = (GOAL / math.sqrt(1 + size / 65536)) ** 3
        alternatives[size] = {
            "geomean_across_other_two_functions_max_if_one_retains_base": {
                fn: math.sqrt(budget / cost[fn]) for fn in FUNCTIONS
            },
            "third_function_max_if_each_other_costs_four": budget / 16,
        }
    group_columns = {
        group: geometric([
            bm["targets"][target]["functions"][fn][group]["mean"]
            for target in TARGETS for fn in FUNCTIONS
        ])
        for group in GROUPS
    }
    fixed_groups = {
        group: math.prod(mean ** GROUPS[k] for k, mean in group_columns.items() if k != group)
        for group in GROUPS
    }
    # Optimistically ignore all code size and slow-tail effects. A uniform
    # replacement costs the same mean on each function and each target.
    group_replacements = {
        group: {
            "overall_with_one_instruction": group_factor,
            "overall_with_two_instructions": group_factor * 2**GROUPS[group],
            "uniform_replacement_mean_needed": (GOAL / group_factor) ** (1 / GROUPS[group]),
        }
        for group, group_factor in fixed_groups.items()
    }
    print(json.dumps({
        "claim": "Conditional envelopes, not universal instruction lower bounds.",
        "seed": baseline["seed"],
        "input_sha256": bm["inputs_sha256"],
        "report_sha256": {"baseline": base_hash, "candidate": candidate_hash},
        "overall_target_strict": GOAL,
        "overall_base_candidate": [bm["scores"]["overall"]["S"], cm["scores"]["overall"]["S"]],
        "by_target": boards,
        "across_target_baseline_function_geomeans": cost,
        "conditional_budgets_equal_size_both_targets": alternatives,
        "across_targets_and_functions_baseline_group_geomeans": group_columns,
        "one_group_only_all_other_means_fixed": group_replacements,
    }, indent=2))


if __name__ == "__main__":
    main()
