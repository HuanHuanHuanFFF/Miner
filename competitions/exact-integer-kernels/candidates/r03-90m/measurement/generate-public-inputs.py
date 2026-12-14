#!/usr/bin/env python3
"""Generate raw EIK scorer inputs from the public, commit-pinned input code.

Only Python's standard library and host gcc are used. Fresh mode compiles and runs the
official harness/hardscan.c with the same sample count, threshold, and derived seeds as
eik.inputs. Published mode uses the pinned reference/hard-*.txt pool for faster exploration.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import random
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


HERE = Path(__file__).resolve().parent
PUBLIC_ROOT = HERE / "public-eik"
KIT_PIN = "5a32428ad4aa23bce737d50a738ace24ddeeed2e"
HARD_SAMPLE_COUNT = 1 << 26
HARD_THRESHOLD_LOG2_ULPS = -18
PINNED_BLOBS = {
    "eik/__init__.py": "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391",
    "eik/config.py": "7ae5f532587370a9ceb1e89fd0c73b8d0b2befbf",
    "eik/inputs.py": "251af90ef3bd1f44d9817b08f13ce0667b383dd9",
    "harness/hardscan.c": "34413d8db77b51fa5871e55796b40294e7f63060",
    "reference/hard-exp.txt": "2a7c26e378701898c920f74d72db7c85f16c64a7",
    "reference/hard-sigmoid.txt": "e68a3ad697784a57f25c935e4cd92a4e225218e4",
    "reference/hard-tanh.txt": "5230903fa8fa980cfb29b43030000dca3bca278e",
}


def git_blob_sha1(data: bytes) -> str:
    header = b"blob " + str(len(data)).encode("ascii") + b"\0"
    return hashlib.sha1(header + data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def verify_pinned_files(root: Path) -> dict:
    result = {}
    for rel, expected in PINNED_BLOBS.items():
        path = root / rel
        data = path.read_bytes()
        actual = git_blob_sha1(data)
        if actual != expected:
            raise SystemExit(f"pinned input mismatch for {rel}: expected {expected}, got {actual}")
        result[rel] = {
            "git_blob_sha1": actual,
            "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data),
        }
    return result


def hardscan_seed(seed: int, fn: str) -> int:
    return int.from_bytes(random.Random(f"{seed}:{fn}:hardscan").randbytes(8), "little")


def prepare_hard_pools(root: Path, out: Path, seed: int, mode: str) -> tuple[Path, dict, dict | None]:
    source_files = root / "reference"
    pool_dir = out / "hard-pool"
    pool_dir.mkdir(parents=True, exist_ok=False)
    details = {}

    if mode == "published":
        for fn in ("sigmoid", "tanh", "exp"):
            src = source_files / f"hard-{fn}.txt"
            dst = pool_dir / src.name
            shutil.copyfile(src, dst)
            details[fn] = {
                "source": "pinned published pool",
                "file": dst.name,
                "words": sum(1 for line in dst.read_text(encoding="ascii").splitlines() if line.strip()),
                "sha256": sha256_file(dst),
            }
        return root, details, None

    gcc = shutil.which("gcc")
    if not gcc:
        raise SystemExit("fresh mode requires the already-installed host gcc; no package is installed")
    compiler_version = subprocess.run([gcc, "--version"], capture_output=True, text=True, check=True).stdout.splitlines()[0]
    compiler_target = subprocess.run([gcc, "-dumpmachine"], capture_output=True, text=True, check=True).stdout.strip()
    source = root / "harness" / "hardscan.c"
    with tempfile.TemporaryDirectory(prefix="eik-hardscan-") as temp_dir:
        scanner = Path(temp_dir) / ("hardscan.exe" if os.name == "nt" else "hardscan")
        proc = subprocess.run(
            [gcc, "-std=c11", "-O2", str(source), "-lm", "-o", str(scanner)],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode:
            raise SystemExit(f"hardscan build failed (exit {proc.returncode}): {proc.stderr[-2000:]}")
        binary_sha256 = sha256_file(scanner)

        fresh_root = out / "fresh-input-root"
        shutil.copytree(root, fresh_root)
        fresh_pools = fresh_root / "reference"
        for fn in ("sigmoid", "tanh", "exp"):
            scan_seed = hardscan_seed(seed, fn)
            dst = pool_dir / f"hard-{fn}.txt"
            with dst.open("wb") as stdout:
                proc = subprocess.run(
                    [str(scanner), fn, str(HARD_SAMPLE_COUNT), str(HARD_THRESHOLD_LOG2_ULPS), str(scan_seed)],
                    stdout=stdout,
                    stderr=subprocess.PIPE,
                    timeout=1800,
                    check=False,
                )
            if proc.returncode:
                raise SystemExit(
                    f"hardscan {fn} failed (exit {proc.returncode}): "
                    f"{proc.stderr.decode('utf-8', errors='replace')[-2000:]}"
                )
            (fresh_pools / f"hard-{fn}.txt").write_bytes(dst.read_bytes())
            count = sum(1 for line in dst.read_text(encoding="ascii").splitlines() if line.strip())
            details[fn] = {
                "source": "official hardscan.c",
                "samples": HARD_SAMPLE_COUNT,
                "threshold_log2_ulps": HARD_THRESHOLD_LOG2_ULPS,
                "scan_seed": scan_seed,
                "file": dst.name,
                "words": count,
                "sha256": sha256_file(dst),
            }

    build = {
        "compiler": compiler_version,
        "target": compiler_target,
        "command": ["gcc", "-std=c11", "-O2", "harness/hardscan.c", "-lm", "-o", "temporary/hardscan"],
        "source_sha256": sha256_file(source),
        "binary_sha256": binary_sha256,
        "exit_code": 0,
        "binary_retained": False,
    }
    return fresh_root, details, build


def input_digest(seed: int, functions: tuple[str, ...], input_module) -> tuple[str, dict]:
    h = hashlib.sha256()
    sets = {}
    for fn in functions:
        for name, words in input_module.draw(seed, fn).items():
            packed = b"".join(w.to_bytes(4, "little") for w in words)
            h.update(f"{fn}:{name}:".encode("ascii") + packed)
            sets[f"{fn}/{name}"] = {
                "count": len(words),
                "sha256_words_le": hashlib.sha256(packed).hexdigest(),
            }
    return h.hexdigest(), sets


def write_inputs(out: Path, seed: int, functions: tuple[str, ...], input_module, target_sample_size: int) -> dict:
    sets_path = out / "input-sets.jsonl"
    digest, set_meta = input_digest(seed, functions, input_module)
    with sets_path.open("w", encoding="utf-8", newline="\n") as f:
        for fn in functions:
            for name, words in input_module.draw(seed, fn).items():
                for index, word in enumerate(words):
                    f.write(json.dumps(
                        {"function": fn, "set": name, "index": index, "word": f"{word:08x}"},
                        separators=(",", ":"),
                    ) + "\n")

    sample = input_module.target_sample(seed, target_sample_size)
    packed_sample = b"".join(w.to_bytes(4, "little") for w in sample)
    sample_path = out / "target-sample.jsonl"
    with sample_path.open("w", encoding="utf-8", newline="\n") as f:
        for index, word in enumerate(sample):
            f.write(json.dumps({"index": index, "word": f"{word:08x}"}, separators=(",", ":")) + "\n")

    return {
        "inputs_sha256": digest,
        "sets": set_meta,
        "inputs_jsonl": {"file": sets_path.name, "sha256": sha256_file(sets_path)},
        "target_sample": {
            "file": sample_path.name,
            "count": len(sample),
            "sha256_words_le": hashlib.sha256(packed_sample).hexdigest(),
            "sha256_jsonl": sha256_file(sample_path),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=666230)
    parser.add_argument("--hard-mode", choices=("fresh", "published"), default="fresh")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--expect-inputs-sha256")
    args = parser.parse_args()

    if not 0 <= args.seed <= 0xFFFFFFFF:
        parser.error("--seed must fit in uint32")
    out = args.out or (HERE / "corpus" / f"seed-{args.seed}-{args.hard_mode}")
    out = out.resolve()
    if out.exists():
        raise SystemExit(f"output directory already exists: {out}")
    out.mkdir(parents=True)

    pinned = verify_pinned_files(PUBLIC_ROOT)
    input_root, hard, hardscan_build = prepare_hard_pools(PUBLIC_ROOT, out, args.seed, args.hard_mode)

    os.environ["EIK_HARD_FRESH"] = "0"
    os.environ["EIK_SCALE"] = "1"
    sys.path.insert(0, str(input_root))
    from eik import config as K, inputs as I  # noqa: E402

    if I.FRESH:
        raise SystemExit("internal error: expected official public input module in published-pool mode")
    corpus = write_inputs(out, args.seed, K.FUNCTIONS, I, K.TARGET_SAMPLE)
    if args.expect_inputs_sha256 and corpus["inputs_sha256"] != args.expect_inputs_sha256.lower():
        raise SystemExit(
            "input digest mismatch: expected "
            f"{args.expect_inputs_sha256.lower()}, got {corpus['inputs_sha256']}"
        )

    manifest = {
        "schema": "eik-public-exploratory-corpus-1",
        "status": "generated",
        "seed": args.seed,
        "hard_mode": args.hard_mode,
        "hard_pool_source": "pinned published pool" if args.hard_mode == "published" else "fresh hardscan",
        "kit_url": "https://github.com/conjectures-io/exact-integer-kernels-miner",
        "kit_commit": KIT_PIN,
        "generator_files": pinned,
        "runtime": {
            "python": sys.version,
            "implementation": platform.python_implementation(),
            "platform": platform.platform(),
            "byteorder": sys.byteorder,
        },
        "official_constants": {
            "set_sizes": K.SET_SIZES,
            "set_weights": K.SETS,
            "target_sample_words": K.TARGET_SAMPLE,
            "hard_samples": HARD_SAMPLE_COUNT,
            "hard_threshold_log2_ulps": HARD_THRESHOLD_LOG2_ULPS,
        },
        "hard_pools": hard,
        "hardscan_build": hardscan_build,
        **corpus,
    }
    manifest_path = out / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "out": str(out),
        "seed": args.seed,
        "hard_mode": args.hard_mode,
        "inputs_sha256": corpus["inputs_sha256"],
        "input_rows": sum(v["count"] for v in corpus["sets"].values()),
        "target_sample_words": corpus["target_sample"]["count"],
        "manifest": str(manifest_path),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
