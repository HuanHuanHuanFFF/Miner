"""Price the measured raw-word interface before giving it a mantissa producer."""

from collections import defaultdict
import gzip
import importlib.util
import json
import math
import sys
from zipfile import ZipFile

import numpy as np

from make import HERE, HI, LO, sha


def inputs():
    path = HERE.parent / "central-budget/screen.py"
    spec = importlib.util.spec_from_file_location("central_budget", path)
    central = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(central)
    archive = central.ZIP.read_bytes()
    assert sha(archive) == central.ZIP_SHA
    with ZipFile(central.ZIP) as z:
        packed = z.read("r05-public-portfolio.jsonl.gz")
        manifest = json.loads(z.read("r05-public-portfolio.json"))
        prior = json.loads(z.read("compare.json"))["champions"][central.REF]
    assert sha(packed) == manifest["raw_sha256"]
    receipt = json.loads((HERE / "receipt.json").read_bytes())
    trace = (HERE / "front-trace.jsonl.gz").read_bytes()
    assert sha(trace) == receipt["raw_sha256"]
    front = {}
    for line in gzip.decompress(trace).splitlines():
        t, f, w, _m, y, n = json.loads(line)
        key = t, f, int(w, 16)
        assert key not in front
        assert bool(int(y, 16)) == (LO <= (key[2] & 0x7fffffff) < HI)
        front[key] = n
    words = defaultdict(list)
    for line in gzip.decompress(packed).splitlines():
        t, f, w, _y, n = json.loads(line)
        words[t, f].append((int(w, 16), n["50"]))
    lanes = {}
    for (t, f), raw in words.items():
        strata = central.strata(raw)
        all_weights = central.measure(strata, f, lambda f, s: None)
        inside = np.array([LO <= (w & 0x7fffffff) < HI for w, _ in raw])
        assert np.max(np.abs(all_weights.sum(axis=0) - 1)) < 2e-12
        base = np.array([n for _, n in raw])
        avg = base @ all_weights
        assert np.allclose(avg, manifest["targets"][t]["lanes"][f]["per_source"]["50"],
                           rtol=0, atol=2e-11)
        interface = np.array([front[t, f, w] for w, _ in raw])
        lanes[t, f] = (base, avg, all_weights, inside, interface)
    assert len(lanes) == 6
    return prior, lanes, receipt, central


def run():
    prior, lanes, trace, central = inputs()
    targets = central.TARGETS
    mean_notes = {}
    for (t, f), (base, avg, mass, inside, cost) in lanes.items():
        joined = inside[:, None] * mass
        selected = joined.sum(axis=0)
        mean_notes[t + "/" + f] = {
            "central_mass": selected.tolist(),
            "old_group_mean": avg.tolist(),
            "old_group_central_mean": ((base @ joined) / selected).tolist(),
            "front_only_central_mean": ((cost @ joined) / selected).tolist(),
            "front_only_outside_mean": ((cost @ (mass - joined)) / (1 - selected)).tolist(),
            "central_development_pairs_cheaper_than_old": int(np.sum(inside & (cost < base))),
            "central_development_pairs": int(np.sum(inside)),
        }

    def score(extra, hit, charged_outside, size, free_choose=False, new_miss=None):
        total = 0.
        for (t, f), (base, avg, mass, inside, cost) in lanes.items():
            if free_choose:
                assert hit == 1 and new_miss is None
                delta = np.where(inside, np.minimum(0, cost + extra - base), 0)
            else:
                miss = base if new_miss is None else new_miss
                delta = np.where(inside, cost + extra + (1 - hit) * miss - base,
                                 cost if charged_outside else 0)
            means = avg + delta @ mass
            assert min(means) >= 1
            h = prior["targets"][t]["functions"][f]["hard"]
            penalty = .1 * math.log1p(max(0., h["p999"] - 20 * means[0]) / 1e6)
            total += float(np.log(means) @ central.WEIGHTS) + .1*math.log(h["mean"]) + penalty
        return math.exp(total / 6) * math.prod((1 + n/65536)**.25 for n in size)

    old_bytes = [prior["bytes"][t] for t in targets]
    shell_bytes = [sum(trace["target"][t]["sections"].values()) for t in targets]
    # Baseline exactly, independent of how the probed interface is called.
    old = score(1000, 1, False, old_bytes, free_choose=True)
    cases = [
        ("whole_new_8KiB_domain_split_free", [8192, 8192], False),
        ("whole_new_8KiB_charge_measured_outside_prefix", [8192, 8192], True),
        ("overlay_measured_shell_only_keep_old", list(map(sum, zip(old_bytes, shell_bytes))), True),
        ("overlay_8KiB_total_extra", [n+8192 for n in old_bytes], True),
    ]

    def last_or_none(pred, hi):
        if not pred(0.):
            return None
        assert not pred(hi)
        a, b = 0., hi
        for _ in range(42):
            m = (a+b)/2
            if pred(m):
                a = m
            else:
                b = m
        return a

    result = {}
    for label, size, outside in cases:
        ratios = {str(k): score(k, 1, outside, size) / old for k in (0, 4, 8, 12)}
        result[label] = {
            "bytes_each_target": size,
            "full_hit_package_ratio_by_extra_instructions": ratios,
            "max_extra_for_ten_percent_full_hit": last_or_none(
                lambda x: score(x, 1, outside, size)/old <= .9, 512),
            "max_uniform_miss_fraction_for_ten_percent_without_producer": last_or_none(
                lambda x: score(0, 1-x, outside, size)/old <= .9, 1),
            "zero_producer_ratio_each_1_in_100k_additional_100k_instruction_miss": (
                score(0, 1.-1e-5, outside, size, new_miss=100_000) / old),
        }
    for k in (0, 4, 8, 12):
        assert score(k, 1, False, old_bytes, free_choose=True) <= old
    return {
        "scope": "pipeline interface cost envelope, not EIK score or a bound on fused alternatives",
        "hard": "frozen prior means and p999; no gains or new misses priced in Hard",
        "outside_whole_new": "give the old outside full instruction count even without its code in the byte budget",
        "append_cost": "uniform extra instructions on every in-domain attempt; misses can additionally pay the old cost",
        "source_sha256": trace["source_sha256"],
        "raw_trace_sha256": trace["raw_sha256"],
        "grid_zip_sha256": central.ZIP_SHA,
        "shell_companion_elf_alloc_bytes": dict(zip(targets, shell_bytes, strict=True)),
        "developer_baseline_proxy": old,
        "group_order": central.GROUPS,
        "pair_attribution": mean_notes,
        "cases": result,
        "free_per_word_selector_existing_total_bytes_ratio": {
            str(k): score(k, 1, False, old_bytes, free_choose=True)/old for k in (0, 4, 8, 12)
        },
    }


if __name__ == "__main__":
    from pathlib import Path

    output = run()
    Path(sys.argv[1]).write_bytes((json.dumps(output, indent=2) + "\n").encode("ascii"))
    print(json.dumps(output["cases"], indent=2))
