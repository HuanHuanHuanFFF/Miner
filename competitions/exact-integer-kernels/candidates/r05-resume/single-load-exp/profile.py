"""Retired-cost diagnostic on an independent fixed word grid.

Run in the pinned official kit directory, pass absolute source paths.
The designated regular official compare is run separately by the runner.
"""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
import re
import statistics
import sys

sys.path.insert(0, str(Path.cwd()))
from eik.emu import Core
from eik.toolchain import guest_image, sha


def table(path):
    text = path.read_text(encoding="ascii")
    bits, guard = (
        int(re.search(r"#define EIK_R05_ONE_LOAD_" + key + r" (\d+)u", text)[1])
        for key in ("SHIFT", "GUARD")
    )
    a = text.index("static const uint32_t eik_r05_one_load_data[")
    b = text.index("};", a)
    rows = [int(k, 16) for k in re.findall(r"0x([0-9a-f]{8})u", text[a:b])]
    assert len(rows) == 1 << (23-bits)
    marker = "static const uint16_t eik_r05_refine_data["
    if marker in text:
        a = text.index(marker)
        b = text.index("};", a)
        correction = [int(k, 16) for k in re.findall(r"0x([0-9a-f]{4})u", text[a:b])]
        assert len(correction) == len(rows) and bits == 11
    else:
        correction = None
    return bits, guard, rows, correction


def categorize(word, bits, guard, rows, correction):
    if not 0xbf800000 <= word < 0xc0000000:
        return "outside"
    u = word - 0xbf800000
    ix = u >> bits
    row = rows[ix]
    slope = (row >> 16) | 0x8000
    p = slope * (row - (u << 5))
    residue = p & 0xfffff
    if guard <= residue <= 0xfffff-guard:
        return "fast"
    if not correction or not correction[ix]:
        return "fallback"
    d = correction[ix]
    r = 1024-(u & 2047)
    p += ((d & 255)-128)*1024 + ((d >> 8)-128)*r + (((r*r >> 4)*slope) >> 15)
    f = p & 0xfffff
    return "refined" if 1100 <= f <= 0xfffff-1100 else "fallback"


def words(bits):
    span = 1 << bits
    for row in range(1 << (23-bits)):
        r = (0x459D * (row+1)) & (span-1)
        yield 0xbf800000 + row*span + r
        yield 0xbf800000 + row*span + (r ^ (span//2))
    for sign in (0, 1):
        for e in range(-31, 8):
            if sign and e == 0:
                continue
            base = (sign << 31) | ((e+127) << 23)
            for i in range(32):
                yield base | (i << 18) | ((0x542399*(i+1)+e*37) & ((1 << 18)-1))


def summarize(pairs):
    base, trial = zip(*pairs, strict=True)
    deltas = [b-a for a, b in pairs]
    return {
        "n": len(pairs), "base_mean": statistics.mean(base),
        "trial_mean": statistics.mean(trial),
        "trial_min": min(trial), "trial_max": max(trial), "mean_delta": statistics.mean(deltas),
        "faster": sum(d < 0 for d in deltas),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("base", type=Path)
    p.add_argument("new", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    bits, guard, rows, correction = table(args.new)
    stats = {}
    raw = args.out.with_suffix(".jsonl.gz")
    with raw.open("wb") as f, gzip.GzipFile(fileobj=f, filename="", mode="wb", mtime=0) as gz:
        for target in ("rv32im", "thumbv6m"):
            a, b = [guest_image(src.resolve(), target) for src in (args.base, args.new)]
            parent, candidate = Core(a, target), Core(b, target)
            groups = {}
            for word in words(bits):
                kind = categorize(word, bits, guard, rows, correction)
                ref, refn = parent.call("exp", word)
                out, outn = candidate.call("exp", word)
                if ref != out:
                    raise AssertionError((target, f"{word:x}", kind, out, ref))
                groups.setdefault(kind, []).append((refn, outn))
                gz.write(json.dumps([target, f"{word:08x}", kind, ref, refn, outn],
                                    separators=(",", ":")).encode("ascii") + b"\n")
            stats[target] = {"images": [sha(a), sha(b)],
                             "paths": {k: summarize(v) for k, v in groups.items()}}
    result = {
        "scope": "development words, not a scored input group or full gate",
        "candidate_sha256": sha(args.new), "parent_sha256": sha(args.base), "targets": stats,
        "raw_sha256": hashlib.sha256(raw.read_bytes()).hexdigest(),
    }
    payload = json.dumps(result, indent=2) + "\n"
    args.out.write_text(payload, encoding="ascii")
    print(payload, end="")


if __name__ == "__main__":
    main()
