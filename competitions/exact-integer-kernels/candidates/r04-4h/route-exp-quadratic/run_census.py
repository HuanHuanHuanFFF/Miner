"""Exhaustively check the research fast path against both published #50 selectors."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from build import PARENT_SHA


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
PARENT = HERE.parents[1] / "r03-90m/analysis/public-champion-50.c"
HEADER_SHA = "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("receipt", type=Path)
    ap.add_argument("--guard", type=int, default=10000)
    ap.add_argument("--balanced", action="store_true")
    ap.add_argument("--cc", default="gcc")
    ap.add_argument("--parent", type=Path, default=PARENT)
    ap.add_argument("--header", type=Path, default=ROOT / ".runtime/eik-r01/eik.h")
    ap.add_argument("--tmp-dir", type=Path, default=ROOT / ".runtime")
    args = ap.parse_args()
    assert sha(args.parent) == PARENT_SHA
    assert sha(args.header) == HEADER_SHA
    cflags = [
        args.cc, "-O2", "-std=c11", "-ffreestanding", "-fno-builtin",
        "-include", str(args.header.resolve()),
    ]
    rows = {}
    with tempfile.TemporaryDirectory(prefix="eik-r04-exp-", dir=args.tmp_dir) as where:
        temp = Path(where)
        probe = temp / "probe.inc"
        generator = [
            sys.executable, "-B", str(HERE / "build.py"), str(probe),
            "--guard", str(args.guard),
        ]
        if args.balanced:
            generator.append("--balanced")
        subprocess.run(generator, check=True)
        for selector in (0, 1):
            obj = temp / "parent.o"
            subprocess.run(cflags + [
                f"-DEIK_SEL={selector}", "-Deik_exp=parent_exp",
                "-Deik_sigmoid=parent_sigmoid", "-Deik_tanh=parent_tanh",
                "-c", str(args.parent), "-o", str(obj),
            ], check=True)
            exe = temp / ("census.exe" if os.name == "nt" else "census")
            subprocess.run(cflags + [
                "-fsanitize=undefined", "-fsanitize-undefined-trap-on-error",
                "-I", str(temp), '-DEIK_R04_PROBE="probe.inc"',
                str(HERE / "census.c"), str(obj), "-o", str(exe),
            ], check=True)
            p = subprocess.run([str(exe)], capture_output=True, check=False, text=True)
            rows[str(selector)] = {
                "exit": p.returncode, "output": json.loads(p.stdout),
            }
        result = {
            "scope": "native #50 differential; template and official targets not run",
            "slope_selection": "floor-certified" if args.balanced else "nearest-binary64",
            "probe_sha256": sha(probe), "header_sha256": HEADER_SHA,
            "reference_sha256": PARENT_SHA,
            "compiler": subprocess.check_output([args.cc, "--version"], text=True).splitlines()[0],
            "selectors": rows,
        }
    args.receipt.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result, indent=2))
    return any(row["exit"] for row in rows.values())


if __name__ == "__main__":
    raise SystemExit(main())
