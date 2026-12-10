"""Pair unmodified official target images on a development input grid.

Run with the pinned kit's Python in its repository directory. This diagnostic
does not import the scorer's input generator or use any official score seed.
"""

import argparse
from collections import defaultdict
import gzip
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys

sys.path.insert(0, str(Path.cwd()))
from eik.emu import Core  # noqa: E402
from eik.toolchain import guest_image, sha  # noqa: E402


TARGETS = ("rv32im", "thumbv6m")
FUNCS = ("sigmoid", "tanh", "exp")
EXPS = (-126, -100, -64, *range(-31, 10), 16, 32, 64, 126, 127)
N = 64


def grid(e, sign):
    pre = (sign << 31) | ((e + 127) << 23)
    for i in range(N):
        # Exactly one significand in each equal stratum. Jitter is only
        # to avoid alignment with a power-of-two table layout.
        jitter = (i * 0x5D588B65 + e * 0x4F1BBCDC + sign * 0x9E3779B1) & 0x1FFFF
        yield pre | (i << 17) | jitter


def stats(data):
    return {
        "mean": round(statistics.mean(data), 6), "median": statistics.median(data),
        "min": min(data), "max": max(data), "n": len(data),
    }


def nominal_mass(e, sign, fn):
    # Quantitative use: rank strata and bound where to spend effort, NOT an
    # official typical score. Uniform significand differs from a Gaussian
    # conditioned on this interval.
    sigma = 1 if fn == "tanh" else 3
    a = math.ldexp(1.0, e) / (sigma * math.sqrt(2))
    side = 0.5 * (math.erfc(a) - math.erfc(2 * a))
    return side * ((1.8 if sign else 0.2) if fn == "exp" else 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("out", type=Path)
    ap.add_argument("sources", nargs="+", help="Pairs of label=/absolute/path")
    args = ap.parse_args()
    sources = dict(arg.split("=", 1) for arg in args.sources)
    assert len(sources) == len(args.sources) and "base" in sources
    sources = {name: Path(path).resolve(strict=True) for name, path in sources.items()}
    source_sha256 = {name: sha(path) for name, path in sources.items()}
    summary = {}
    mismatches = []
    raw_name = args.out.with_suffix(".jsonl.gz")

    with raw_name.open("wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as gz:
        for target in TARGETS:
            images = {label: guest_image(path, target) for label, path in sources.items()}
            cores = {label: Core(path, target) for label, path in images.items()}
            rows = []
            for fn in FUNCS:
                for e in EXPS:
                    for sign in (0, 1):
                        count = defaultdict(list)
                        for word in grid(e, sign):
                            outputs = {label: core.call(fn, word) for label, core in cores.items()}
                            expected = outputs["base"][0]
                            for label, (answer, steps) in outputs.items():
                                count[label].append(steps)
                                if expected != answer:
                                    mismatches.append([target, fn, f"{word:08x}", label, answer, expected])
                                    if len(mismatches) > 20:
                                        raise RuntimeError(f"widespread mismatches: {mismatches!r}")
                            gz.write(json.dumps(
                                [target, fn, e, sign, f"{word:08x}", outputs], separators=(",", ":"),
                            ).encode("ascii") + b"\n")
                        rows.append({
                            "function": fn, "e": e, "sign": sign,
                            "nominal_typical_mass": nominal_mass(e, sign, fn),
                            "instructions": {label: stats(data) for label, data in count.items()},
                            "paired_delta": {
                                label: stats([b - a for a, b in zip(count["base"], data, strict=True)])
                                for label, data in count.items() if label != "base"
                            },
                        })
            summary[target] = {"images": {label: sha(p) for label, p in images.items()}, "rows": rows}
    data = {
        "schema": "EIK-r04-exponent-grid-v1",
        "scope": "exploratory signed-binade grid, not an official score or a confirmation sample",
        "source_sha256": source_sha256,
        "labels": list(sources),
        "data": summary,
        "mismatches": mismatches,
        "raw_sha256": hashlib.sha256(raw_name.read_bytes()).hexdigest(),
    }
    args.out.write_text(json.dumps(data, indent=2) + "\n", encoding="ascii")
    print(f"profile summary: {args.out}; raw: {raw_name}; mismatches: {len(mismatches)}")
    raise SystemExit(bool(mismatches))


if __name__ == "__main__":
    main()
