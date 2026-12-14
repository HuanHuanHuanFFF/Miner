"""Charge local instruction costs and derive a seedless whole-package ceiling."""

import json
import math

from body import LO, HI
from cert import HERE


def read(name):
    return json.loads((HERE/name).read_text())


def mix(p1, p3):
    return .2*p1+.8*p3


def optimistic_ratio(savings_max, p, include_adversarial_hard):
    # Changing only tanh on Thumb is one of six lanes (3 functions*2 targets).
    # Remaining means are >=1; if at most D instructions are removed per
    # affected call, old_mean <= new_mean + D*p. No cost for missed dispatch.
    coeff = {"typical": .55, "wide": .30, "uniform": .05}
    effect = sum(coeff[k]*math.log1p(savings_max*v) for k,v in p.items())
    if include_adversarial_hard:
        # All Hard words hypothetically affected. Max quantile drop <= D;
        # dropping typical mean can only worsen the excess-tail penalty.
        effect += .10*math.log1p(savings_max) + .10*math.log1p(savings_max/1e6)
    return math.exp(-effect/6)


def main():
    cert, tail = read("cert-receipt.json"), read("tail-layout.json")
    tab = tail["targets"]["thumbv6m"]
    d = max(lane["old"]["max"] for lane in tab["by_lane"].values()) - 1
    m = cert["mass"]
    p = {"typical":mix(m["typical_norm_1"], m["typical_norm_3"]),
         "wide":m["wide_uniform_exp_and_mantissa"], "uniform":m["uniform"]}
    body = {}
    for name in ("", "-phase"):
        host = read(f"body-host{name}-full.json")
        isa = read(f"body{name}-layout.json")
        assert host["mismatches"] == [0,0] and host["new_only"] == [0,0]
        by = {}
        for target, diag in isa["result"].items():
            v = diag["both_certified"]
            assert v["new"]["min"] > v["old"]["max"] and diag["new_only"] == 0
            by[target] = {
                "same_word_sample_size": v["new"]["n"],
                "legacy_hit_mean":v["old"]["mean"], "replacement_hit_mean":v["new"]["mean"],
                "observed_relative_saving":v["nominal_instruction_saving_fraction"],
                "free_choice_development_grid_best_case_saving":0,
            }
        body[name or "center"] = {
            "unresolved_both_signs": 2*(HI-LO)-sum(host["new_hit"]),
            "accepted_both_signs": sum(host["new_hit"]),
            "accepted_fraction": sum(host["new_hit"])/(2*(HI-LO)), "target_results":by,
        }
    result = {
        "seed":None, "goal_strictly_below":6.557081889669365,
        "scope":"analytical public distribution masses and local instruction proxies; "
                "not official paired S, not an arbitrary-kernel lower bound",
        "only_affected_lane":"Thumb tanh (known t_tw_low2 caller)",
        "call_mass":p, "local_seen_M0_instruction_mean": [tab["mean_old"],tab["mean_new"]],
        "hypothetical_max_saved_each_affected_call":d,
        "assumes":"grant one instruction on every known call; held-fixed caller and other lanes, "
                  "no added overhead and same code/table size charge; max old from typed local proxy",
        "optimistic_saved_mean_instructions_by_group":{k:d*v for k,v in p.items()},
        "optimistic_improvement_bound_without_hard":1-optimistic_ratio(d,p,False),
        "optimistic_improvement_bound_even_if_all_hard_words_affected":1-optimistic_ratio(d,p,True),
        "central_variants":body,
    }
    text = json.dumps(result,indent=2)+"\n"
    (HERE/"gate-receipt.json").write_text(text,encoding="ascii",newline="\n")
    print(text,end="")


if __name__ == "__main__":
    main()
