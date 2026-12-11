"""Seedless conditional budgets, not a substitute for official paired evaluation."""

import json
import math

from research import HERE


GOAL = 6.557081889669365
CAP = 65536


def typical_ceiling(wide, hard, uniform, rv_bytes, m0_bytes):
    # GM over the six target/function means folds the fractional power
    # through the geometric mean. Drop the hard-tail penalty (>= 1).
    size = ((1+rv_bytes/CAP)*(1+m0_bytes/CAP))**0.25
    return (GOAL/(wide**.30*hard**.10*uniform**.05*size))**(1/.55)


def main():
    names = [
        ("target-receipt.json", "wc_tanh_pair"),
        ("target-receipt-synth.json", "wc_tanh_ten_instruction_prefix_first"),
        ("target-receipt-synth.json", "wc_tanh_wide_proxy_first"),
        ("target-receipt.json", "wc_sigmoid_mirror"),
        ("target-receipt.json", "wc_sigmoid_unsigned"),
    ]
    local = {}
    for path, name in names:
        receipt = json.loads((HERE/path).read_text())
        local[name] = {}
        for target, data in receipt["targets"].items():
            row = data[name]
            p = receipt["cost_gate"][name][target]["nominal_wide_fraction"]
            paired = row["delta_vs_older_pinned_#50"]["hit"]
            local[name][target] = {
                "nominal_wide_fraction": p,
                "matching_exploratory_words": paired["n"],
                "probe_minus_older_pinned_50_hit_instructions": paired["mean"],
                "max_mean_extra_instructions_per_miss_to_break_even_if_hit_delta_transfers":
                    -p*paired["mean"]/(1-p),
                "probe_miss_instructions_including_sentinel_return": row["miss"]["mean"],
            }
    presets = [
        (1, 1, 1, 0, 0),
        (4, 6, 3, 0, 0),
        (4, 6, 3, 8192, 8192),
        (4, 8, 3, 8192, 8192),
        (8, 8, 4, 8192, 8192),
    ]
    out = {
        "seed": None, "goal_strictly_below": GOAL,
        "meaning": "conditional algebra on instruction means, not measured score or universal lower bound",
        "coverage": {
            "tanh_wide_nominal": 21/40, "sigmoid_wide_nominal": 20/40,
            "tanh_typical_mass_if_normal_sigma_1": math.erf(2**-10/math.sqrt(2)),
            "sigmoid_typical_mass_if_normal_sigma_3": math.erf(2**-11/(3*math.sqrt(2))),
            "exp_coverage": 0,
        },
        "break_even_assumption": "Transfer observed hit deltas to uniform-exponent/mantissa Wide "
                                "and leave miss cost the same except additive dispatch; not measured",
        "break_even": local,
        "typical_ceiling_assumption": "Ignore hard-tail penalty; group means are geometric means "
                                      "of the six target/function means",
        "typical_ceiling": [
            dict(wide=a, hard=b, uniform=c, bytes_rv=d, bytes_m0=e,
                 typical_GM_must_be_strictly_less_than=typical_ceiling(a, b, c, d, e))
            for a, b, c, d, e in presets],
    }
    text = json.dumps(out, indent=2)+"\n"
    (HERE/"cost-receipt.json").write_text(text, encoding="ascii", newline="\n")
    print(text, end="")


if __name__ == "__main__":
    main()
