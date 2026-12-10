"""Exact #50 microblock shapes: dense IDs, shared dictionaries, and model entropy."""
from collections import Counter
import ctypes as ct
from hashlib import sha256
from math import ceil, fsum, log2
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
import json
import os
import sys
import numpy as np


PARENT_HASH = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
E = range(126, 130)  # [0.5, 8), fixed binary32 word binades
WORDS = 1 << 23
N = (32, 64)
FN = ("sigmoid-positive", "tanh-positive")


def patterns(diff):
    keys = np.ascontiguousarray(diff).view(f"V{diff.shape[1]}").ravel()
    key, count = np.unique(keys, return_counts=True)
    out = Counter(dict(zip(map(bytes, key), map(int, count), strict=True)))
    assert len(out) == len(key) and out.total() == len(keys)
    assert all(len(k) == diff.shape[1] for k in out)
    runs = 1 + int(np.count_nonzero(keys[1:] != keys[:-1]))
    return out, runs


def metrics(counts, n):
    tiles = counts.total()
    u = len(counts)
    bits = (max(1, u) - 1).bit_length()
    hbits = fsum(count * log2(tiles / count) for count in counts.values())
    width = max((max(k) for k in counts), default=0).bit_length()
    return {"tiles": tiles, "unique": u, "id_bits": bits,
            "fixed_id_bytes": (tiles * bits + 7) // 8,
            "entropy_bits_per_tile": hbits / tiles if tiles else 0,
            "zero_order_ideal_id_bytes": ceil(hbits / 8),
            "literal_dict_bytes": (u * (n - 1) * width + 7) // 8,
            "top1_tiles": max(counts.values(), default=0)}


def sample(oracle):
    raw = np.empty(WORDS, np.uint32)
    rows = []
    kinds = ("raw", "free_min_drop_constant")
    totals = {(n, kind, fn): Counter() for n in N for kind in kinds for fn in FN}
    for f, fn in enumerate(FN):
        previous = None
        for e in E:
            start = e << 23
            oracle(f, start, WORDS, raw.ctypes.data_as(ct.POINTER(ct.c_uint32)))
            if raw.max() > 0x3f800000 or (previous is not None and int(raw[0]) < previous):
                raise AssertionError("nonmonotone or invalid output at input binade boundary")
            previous = int(raw[-1])
            # uint32 subtraction yields a huge value if the sequence decreases.
            d = raw[1:] - raw[:-1]
            max_d = int(d.max())
            if max_d > 255:
                raise AssertionError("unexpected unsigned delta")
            for n in N:
                blocks = (raw.reshape(-1, n)[:, 1:] - raw.reshape(-1, n)[:, :-1]).astype(np.uint8)
                # Verify exact normalization and reconstruction in word coordinates.
                m = blocks.min(axis=1, keepdims=True)
                normalized = blocks - m
                assert np.array_equal(normalized + m, blocks)
                assert np.array_equal(blocks.sum(axis=1), raw[n-1::n] - raw[::n])
                p, runs = patterns(blocks)
                q, _ = patterns(normalized)
                constant = q.pop(bytes(n - 1), 0)
                totals[n, "raw", fn].update(p)
                totals[n, "free_min_drop_constant", fn].update(q)
                rows.append({"fn": fn, "exponent": e-127, "n": n, "max_adjacent_delta": max_d,
                             "constant_tiles_free_skip": constant, "raw_id_runs": runs,
                             "raw": metrics(p, n), "free_min_drop_constant": metrics(q, n)})

    pooled = {}
    for n in N:
        for key in kinds:
            a, b = (totals[n, key, fn] for fn in FN)
            typed = [x[key] for x in rows if x["n"] == n]
            pooled[f"{n}/{key}"] = {
                "global_ID": metrics(a + b, n),
                "per_function_ID": {fn: metrics(totals[n, key, fn], n) for fn in FN},
                "shared_unique_across_functions": len(a.keys() & b.keys()),
                "unique_if_no_dict_sharing": sum(row["unique"] for row in typed),
                "local_ID_bytes_sum_free_fn_exponent_dispatch": sum(row["fixed_id_bytes"] for row in typed),
                "local_zero_order_ID_bytes_sum_free_fn_exponent_dispatch":
                    sum(row["zero_order_ideal_id_bytes"] for row in typed),
                "local_zero_order_ID_bytes_by_fn":
                    {fn: sum(x[key]["zero_order_ideal_id_bytes"] for x in rows if x["n"] == n and x["fn"] == fn)
                     for fn in FN},
            }
    return {"source_sha256": PARENT_HASH, "input_range": "[0.5,8)", "words_per_fn": WORDS * len(E),
            "per_binade": rows, "pooled": pooled}


def main():
    here = Path(__file__).resolve().parent
    parent = here.parents[1] / "r03-90m" / "analysis" / "public-champion-50.c"
    assert sha256(parent.read_bytes()).hexdigest() == PARENT_HASH
    with TemporaryDirectory(dir=here) as tmp:
        library = Path(tmp) / ("microblock.dll" if os.name == "nt" else "microblock.so")
        cmd = ["gcc", "-std=c11", "-O2", "-shared", "-DEIK_SEL=1", "-include", "stdint.h",
               str(parent), str(here / "microblock_oracle.c"), "-o", str(library)]
        if os.name != "nt":
            cmd.insert(1, "-fPIC")
        run(cmd, check=True)
        # Windows keeps DLLs open in the process that loaded them; use a child.
        run([sys.executable, "-B", str(Path(__file__).resolve()), str(library)], check=True)


if __name__ == "__main__":
    if len(sys.argv) == 2:
        lib = ct.CDLL(str(Path(sys.argv[1]).resolve()))
        oracle = lib.microblock_oracle
        oracle.argtypes = [ct.c_uint32] * 3 + [ct.POINTER(ct.c_uint32)]
        oracle.restype = None
        print(json.dumps(sample(oracle), indent=2))
    else:
        main()
