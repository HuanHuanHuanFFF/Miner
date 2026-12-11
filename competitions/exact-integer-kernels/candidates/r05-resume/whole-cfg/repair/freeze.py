"""Check and bind the local handoff packet; never invokes an official runner."""

import json

from build import HERE, INPUTS, json_write, sha
from check import DRIVER_SHA, EXPECTED, FLAGS, HEADER_SHA, PAIRS, driver_bytes, source_paths
from prove import compute


def load(name):
    return json.loads((HERE / name).read_bytes())


def main():
    refs = source_paths()
    hashes = {k: sha(p.read_bytes()) for k, p in refs.items()}
    public_sha = hashes.pop("base")
    source_info = load("sources.json")
    for key, digest in hashes.items():
        assert source_info[key] == {"file": INPUTS[key][2], "input_sha256": INPUTS[key][1],
                                    "sha256": digest, "bytes": refs[key].stat().st_size}
    names = ["README.md", "build.py", "check.py", "prove.py", "witness.py", "freeze.py", "sources.json",
             "indices.json", "witness.json", *(INPUTS[k][2] for k in hashes)]
    receipts = {}
    driver_sha = sha(driver_bytes())
    for sel in (0, 1):
        name = f"check-selector-{sel}.json"
        rec = load(name)
        assert rec["selector"] == sel and rec["flags"] == FLAGS and rec["header_sha256"] == HEADER_SHA
        assert rec["sources_sha256"] == {"base": public_sha, **hashes}
        assert rec["adapted_driver_sha256"] == driver_sha and rec["original_driver_sha256"] == DRIVER_SHA
        assert rec["mismatches"] == rec["traps"] == 0
        assert rec["comparison_pairs"] == list(PAIRS)
        assert rec["original_harness_cfg_and_prune_vs_public50"] == EXPECTED
        assert rec["comparisons_per_pair"] == {k: v // 2 for k, v in EXPECTED.items()}
        assert rec["comparisons_total"] == (EXPECTED["total"] // 2) * len(PAIRS)
        receipts[sel] = {"file": name, "total": rec["comparisons_total"],
                         "mismatches": rec["mismatches"], "traps": rec["traps"]}
        names.append(name)
    assert load("indices.json") == compute()
    witness = load("witness.json")
    assert witness["sources_sha256"] == hashes and witness["header_sha256"] == HEADER_SHA and witness["flags"] == FLAGS
    directed = {sel: len(rows) for sel, rows in witness["selectors"].items()}
    assert directed == {"0": 167, "1": 14}
    assert not list(HERE.glob("*work-*"))
    json_write("FROZEN.json", {
        "parent_sha256": public_sha, "candidates": hashes, "sources": source_info,
        "status": "diagnostic handoff, not a full legality/correctness certification",
        "old_frozen_sources": "unchanged; do not dispatch",
        "host_native": receipts, "directed_words_per_selector_per_source": directed,
        "target_fixed_runner": "NOT_RUN", "official_fullcheck": "NOT_RUN",
        "bytes_and_sha256": {n: {"bytes": (HERE / n).stat().st_size, "sha256": sha((HERE / n).read_bytes())}
                             for n in sorted(names)},
    })
    print("Frozen sources and receipts:", hashes)


if __name__ == "__main__":
    main()
