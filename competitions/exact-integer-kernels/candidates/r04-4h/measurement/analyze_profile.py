"""Attribute the r04 target diagnostic to out-of-scope, guard and fast returns."""

import argparse
from collections import defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import re
import statistics


R04 = Path(__file__).resolve().parents[1]


def load_view(path, symbol, expected, count):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected
    c = raw.decode("ascii")
    start = c.index(symbol + "[")
    part = c[start:c.index("};", start)]
    values = re.findall(r"\{0x([0-9a-f]{8})u,\s*0x([0-9a-f]{8})u\}", part)
    assert len(values) == count
    return [tuple(int(v, 16) for v in pair) for pair in values]


def exp_class(fn, w, exp):
    if fn != "exp" or not 0xBF800000 <= w < 0xC0800000:
        return "outside"
    u = w - 0xBF800000
    _, packed = exp[u >> 14]
    t = (u & 16383) - 8192
    linear = (packed >> 14) * t
    quad = (linear >> (24 - (u >> 23))) * t
    p = (linear - quad + ((packed & 16383) << 2) + 32768) & 65535
    return "fast" if 9600 <= p <= 65535 - 9600 else "fallback"


def logistic_class(fn, w, logistic):
    if fn == "sigmoid":
        u = w - 0x3F900000
    elif fn == "tanh":
        u = (w & 0x7FFFFFFF) - 0x3F100000
    else:
        return "outside"
    if not 0 <= u < 0x1700000:
        return "outside"
    base_phase, slope_curve = logistic[u >> 14]
    t = (u & 16383) - 8192
    p = (slope_curve >> 14) * t
    q = ((slope_curve & 16383) * t >> 19) * t
    v = p - q + ((base_phase & 255) << 10)
    if fn == "sigmoid":
        v += ((base_phase >> 8 & 1) + 1) << 18
        mask = 0x7FFFF
    else:
        v += 131072
        mask = 0x3FFFF
    return "fast" if 10500 <= (v & mask) <= mask - 10500 else "fallback"


def mean(stats):
    return round(statistics.mean(stats), 4)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("summary", type=Path, help="binade-profile.json")
    args = ap.parse_args()
    raw = args.summary.with_suffix(".jsonl.gz").read_bytes()
    summary = json.loads(args.summary.read_bytes())
    assert summary["raw_sha256"] == hashlib.sha256(raw).hexdigest()
    assert not summary["mismatches"]
    exp = load_view(
        R04 / "route-exp-quadratic/entry.c", "eik_r04_exp_rows",
        summary["source_sha256"]["exp-two-mul"], 1024,
    )
    logistic = load_view(
        R04 / "route-logistic-short/entry.c", "eik_r04_logistic_rows",
        summary["source_sha256"]["logistic"], 1472,
    )
    groups = defaultdict(list)
    oracle = defaultdict(list)
    for row in gzip.decompress(raw).splitlines():
        target, fn, _, _, word, outcomes = json.loads(row)
        w = int(word, 16)
        assert all(out[0] == outcomes["base"][0] for out in outcomes.values())
        oracle[target, fn].append((
            outcomes["base"][1], min(out[1] for out in outcomes.values()),
        ))
        for label, classify, table in (
            ("exp-two-mul", exp_class, exp), ("logistic", logistic_class, logistic),
        ):
            if (fn == "exp") != (label == "exp-two-mul"):
                continue
            base, trial = outcomes["base"], outcomes[label]
            assert trial[0] == base[0], row
            groups[target, label, fn, classify(fn, w, table)].append((base[1], trial[1]))
    reports = []
    for (target, label, fn, group), xs in sorted(groups.items()):
        d = [b - a for a, b in xs]
        reports.append({
            "target": target, "candidate": label, "function": fn, "group": group,
            "n": len(xs), "base_mean": mean([a for a, _ in xs]),
            "new_mean": mean([b for _, b in xs]),
            "mean_delta": mean(d), "min_delta": min(d), "max_delta": max(d),
            "faster_words": sum(x < 0 for x in d),
        })
    oracle_report = []
    for (target, fn), xs in sorted(oracle.items()):
        gain = [a - b for a, b in xs]
        oracle_report.append({
            "target": target, "function": fn, "n": len(xs),
            "faster_words": sum(g > 0 for g in gain),
            "mean_saved": mean(gain), "max_saved": max(gain),
        })
    print(json.dumps({
        "path_classes": reports,
        "free_pointwise_best_of_all_tested_sources": oracle_report,
    }, indent=2))


if __name__ == "__main__":
    main()
