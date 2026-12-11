"""Optimistic lane-mask pricing using only archived #50 development words."""

from collections import defaultdict
from hashlib import sha256
from itertools import combinations
import gzip
import json
import math
from pathlib import Path
from zipfile import ZipFile

import numpy as np

from screen import LANES

HERE = Path(__file__).resolve().parent
ZIP = HERE.parents[1] / "r05-resume/measurement/artifact-48755072668.zip"
ZIP_SHA = "23fca8599904704734047723a341e658d65b3854d9b1a923ad7e14457e43c1df"
SRC_SHA = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
TARGETS = ("rv32im", "thumbv6m")
FUNCTIONS = ("exp", "sigmoid", "tanh")
BITS = 1 << 23
OLD_SIZES = (18960, 20500)  # fixed bytes, also in r06 footprint-budget/README.md
WT = np.array([.55, .30, .05]*3) / 3
TABLE_BYTES = 16 * len(LANES)

# Deliberately generous static operation graph: compares/branches and
# each integer instruction have unit cost; loads fit, literals free.
COMMON = {"raw_exponent_extract": 2, "domain_subtract_check": 2}
LOCATE = {"index_scale_add": 2, "load_anchor_check_disabled": 2}
DECODE = {
    "mantissa_mask": 1, "load_other_fields": 3, "exact_products_adds": 5,
    "q3_ties_even": 5, "add_even_base": 1, "return": 1,
}
PRICE = {
    "full_raw_record_graph": {"hit": (27, 27, 26), "off": (5,)*3, "disabled": (12, 12, 9)},
    "discounted_rejection_keep_hit": {"hit": (27, 27, 26), "off": (2,)*3, "disabled": (2,)*3},
    "oracle_1_op_no_dispatch": {"hit": (1,)*3, "off": (0,)*3, "disabled": (0,)*3},
}
assert sum(COMMON.values())+sum(LOCATE.values())+sum(DECODE.values()) == 24


def weights(fn, w):
    e, s, m = (w >> 23) & 255, w >> 31, w & (BITS-1)
    n = 64 if 96 <= e <= 134 else 4
    w_unif = 1/(512*n)
    w_wide = 1/(78*n) if n == 64 else 0.
    if e == 0 or e == 255:
        return (0., w_wide, w_unif)
    j = m // (BITS//n)
    lo, hi = math.ldexp(1+j/n, e-127), math.ldexp(1+(j+1)/n, e-127)

    def half_norm(sd):
        k = sd * math.sqrt(2)
        return math.erfc(lo/k) - math.erfc(hi/k)

    typ = ((.9 if s else .1) * half_norm(3) if fn == "exp" else
           .5 * (.8 * half_norm(3) + .2 * half_norm(1)))
    return typ, w_wide, w_unif


def read_dev():
    assert sha256(ZIP.read_bytes()).hexdigest() == ZIP_SHA
    # Read exactly the two development members. No compare, Hard or confirm data.
    with ZipFile(ZIP) as arc:
        dev = arc.read("r05-public-portfolio.jsonl.gz")
        manifest = json.loads(arc.read("r05-public-portfolio.json"))
    assert sha256(dev).hexdigest() == manifest["raw_sha256"]
    assert manifest["source_sha256"]["50"] == SRC_SHA
    samples = defaultdict(list)
    for line in gzip.decompress(dev).splitlines():
        t, fn, w, _out, costs = json.loads(line)
        i = int(w, 16)
        e = ((i >> 23) & 255) - 127
        case = fn if fn == "tanh" else fn + ("-" if i >> 31 else "+")
        tag = LANES.index((case, e)) if -5 <= e < 4 else -1
        samples[t, fn].append((i, weights(fn, i), costs["50"], tag))
    data = {}
    for (t, fn), seq in samples.items():
        assert len(seq) == len({s[0] for s in seq}) == 6728
        w = np.array([s[1] for s in seq])
        c = np.array([s[2] for s in seq])
        tags = np.array([s[3] for s in seq])
        assert np.max(abs(w.sum(axis=0)-1)) < 2e-12
        mean = c @ w
        reported = manifest["targets"][t]["lanes"][fn]["per_source"]["50"]
        assert max(abs(a-b) for a, b in zip(mean, reported, strict=True)) < 2e-11
        data[t, fn] = w, c, tags, mean
    return data, manifest["raw_sha256"]


def prices(data, target, plan):
    old = np.concatenate([data[target, fn][3] for fn in FUNCTIONS])
    base = old.copy()
    gains = np.zeros((len(LANES), len(old)))
    for k, fn in enumerate(FUNCTIONS):
        w, c, tags, _ = data[target, fn]
        block = slice(3*k, 3*k+3)
        miss = np.where(tags >= 0, plan["disabled"][k], plan["off"][k])
        base[block] += miss @ w
        for i in range(len(LANES)):
            hit = tags == i
            # Grant free opt-out to the priced miss on any word of a feasible
            # lane. This only increases savings; feasibility is still for complete lanes.
            gains[i, block] = np.maximum(0, c[hit] + miss[hit] - plan["hit"][k]) @ w[hit]
    return old, base, gains


def enumerate_masks(old, base, gains, triples):
    """Branch & bound minimizes the positive weighted group cost on one ISA.

    At entry, an available lane does not close a conflict with two selected
    lanes. Adding i removes all remaining j in a conflict with i and a selected
    lane. At both children, substituting *all* remaining gains can only lower
    the objective; all individual gains are nonnegative by construction.
    """
    order = sorted(range(len(LANES)), key=lambda i: -float(gains[i] / base @ WT))
    ix = {i: j for j, i in enumerate(order)}
    gx = gains[order]
    B = len(gx)
    forbid = [[0]*B for _ in range(B)]
    for ids in triples:
        for a, b in combinations(ids, 2):
            (c,) = set(ids)-{a, b}
            forbid[ix[a]][ix[b]] |= 1 << ix[c]
            forbid[ix[b]][ix[a]] |= 1 << ix[c]

    def cost(gain):
        x = (base-gain)/old
        assert np.all(x > 0)
        return float(np.log(x) @ WT)

    best = cost(np.zeros_like(base))
    best_sel = ()
    visits = 0
    cut = 0

    def walk(can, selected, got, all_remaining):
        nonlocal best, best_sel, visits, cut
        visits += 1
        # A margin (several orders larger than the floating rounding error on
        # these positive group sums) avoids declaring preferences on ties.
        if cost(got + all_remaining) > best + 1e-12:
            cut += 1
            return
        if not can:
            value = cost(got)
            if value < best:
                best, best_sel = value, selected
            return
        bit = can & -can
        i = bit.bit_length()-1
        can ^= bit
        rest = all_remaining - gx[i]
        ban = 0
        for j in selected:
            ban |= forbid[i][j]
        removed = can & ban
        updated = rest
        while removed:
            low = removed & -removed
            updated = updated - gx[low.bit_length()-1]
            removed ^= low
        walk(can & ~ban, (*selected, i), got + gx[i], updated)
        walk(can, selected, got, rest)

    walk((1 << B)-1, (), np.zeros_like(base), gx.sum(axis=0))
    selected = sorted(order[i] for i in best_sel)
    assert not any(all(i in selected for i in ids) for ids in triples)
    chosen_gain = gains[selected].sum(axis=0)
    assert abs(best-cost(chosen_gain)) < 1e-12
    return {
        "feasible_wrt_witnesses_only_lane_indices": selected,
        "feasible_wrt_witnesses_only_lane_list": [LANES[i] for i in selected],
        "baseline_dev_group_means_by_function": old.reshape(3, 3).tolist(),
        "modeled_best_group_means_by_function": (base-chosen_gain).reshape(3, 3).tolist(),
        "conditional_instruction_factor_no_size": math.exp(best),
        "no_conflicts_instruction_factor_no_size": math.exp(cost(gains.sum(axis=0))),
        "nodes_visited": visits, "optimistic_cutoffs": cut,
    }


def choose_pair(x):
    return math.sqrt(math.prod(x))


def size_factor(sizes):
    return math.prod(((65536+n)/(65536+o))**.25 for n, o in zip(sizes, OLD_SIZES, strict=True))


def main():
    source = (HERE/"screen.json").read_bytes()
    bounds = json.loads(source)
    assert [list(i) for i in LANES] == bounds["lane_order"]
    triples = [cert[:3] for cert in bounds["conflicts"]]
    data, dev_hash = read_dev()
    result = {
        "scope": "cost proxy conditional on fixed layout, development strata, #50 prices for slow paths; not S",
        "source_screen_sha256": sha256(source).hexdigest(),
        "developer_archive_sha256": ZIP_SHA, "developer_trace_member_sha256": dev_hash,
        "reference_source_sha256": SRC_SHA, "words": 40368,
        "function_order": FUNCTIONS, "group_order": ["typical", "wide", "uniform"],
        "group_weights_hard_tail_fixed": [.55, .30, .05],
        "optimism": [
            "different best masks on the two ISAs allowed; each mask satisfies only necessary triple constraints",
            "free use of the faster of charged hit or charged miss inside a feasible lane",
            "two shape generators, constant materialization, spills, and all postulated encoding are free",
            "miss pays charged raw edge plus same-word full #50 reference, not actual fallback",
        ],
        "baseline_fixed_bytes": OLD_SIZES,
        "minimum_new_explicit_records_bytes": TABLE_BYTES,
        "operation_graph": {
            "common_bounds": COMMON, "sign_extract_and_interleaved_index_non_tanh": 3,
            "lookup_and_reject": LOCATE, "decode": DECODE, "sign_restore_tanh": 2,
            "domain_or_disabled_reject_handoff": 1,
        },
        "scenarios": {},
    }
    for name, plan in PRICE.items():
        per = {t: enumerate_masks(*prices(data, t, plan), triples) for t in TARGETS}
        r = choose_pair([s["conditional_instruction_factor_no_size"] for s in per.values()])
        full = choose_pair([s["no_conflicts_instruction_factor_no_size"] for s in per.values()])
        result["scenarios"][name] = {
            "operation_price_per_function": plan, "per_target": per,
            "instruction_only_factor": r,
            "new_package_8KiB_factor": r * size_factor((8192,)*2),
            "no_conflicts_new_package_8KiB_factor": full * size_factor((8192,)*2),
            "append_records_to_old_no_new_code_factor":
                r * size_factor(tuple(o+TABLE_BYTES for o in OLD_SIZES)),
            "new_package_only_records_factor": r * size_factor((TABLE_BYTES,)*2),
            "maximum_equal_total_B_per_ISA_at_0_90_ratio":
                (0.90/r)**2 * choose_pair([65536+s for s in OLD_SIZES])-65536,
        }
        print(name, "instruction", f"{r:.8f}", "8 KiB", f"{r*size_factor((8192,)*2):.8f}",
              "no conflicts at 8 KiB", f"{full*size_factor((8192,)*2):.8f}",
              "nodes", [p["nodes_visited"] for p in per.values()])
    (HERE/"budget.json").write_text(json.dumps(result, indent=2)+"\n", encoding="ascii")


if __name__ == "__main__":
    main()
