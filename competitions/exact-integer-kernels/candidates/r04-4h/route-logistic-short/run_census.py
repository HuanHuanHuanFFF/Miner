"""Reproduce the host differential in one temporary directory."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from build import HERE, PARENT_SHA


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    gcc = os.environ.get("CC", "gcc")
    runtime = HERE.parents[4] / ".runtime"
    parent = HERE.parents[1] / "r03-90m/analysis/public-champion-50.c"
    header = runtime / "eik-r01/eik.h"
    assert sha(parent) == PARENT_SHA
    assert sha(header) == "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
    args = [gcc, "-O2", "-std=c11", "-ffreestanding", "-fno-builtin", "-include", str(header)]
    results = []
    with tempfile.TemporaryDirectory(prefix="eik-r04-logistic-", dir=runtime) as temp:
        work = Path(temp)
        probe, obj = work / "probe.inc", work / "parent.o"
        exe = work / ("probe.exe" if os.name == "nt" else "probe")
        subprocess.run([sys.executable, "-B", str(HERE / "build.py"), str(probe)], check=True)
        for selector in (0, 1):
            subprocess.run(args + [
                f"-DEIK_SEL={selector}", "-Deik_sigmoid=parent_sigmoid",
                "-Deik_tanh=parent_tanh", "-Deik_exp=parent_exp",
                "-c", str(parent), "-o", str(obj),
            ], check=True)
            subprocess.run(args + [
                "-fsanitize=undefined", "-fsanitize-undefined-trap-on-error",
                "-I", str(work), '-DEIK_R04_PROBE="probe.inc"',
                str(HERE / "census.c"), str(obj), "-o", str(exe),
            ], check=True)
            check = subprocess.run([str(exe)], capture_output=True, text=True)
            results.append({
                "selector": selector, "exit": check.returncode,
                "result": json.loads(check.stdout),
            })
        receipt = {
            "scope": "accepted-domain native #50 differential, not a target score or absolute full gate",
            "compiler": subprocess.check_output([gcc, "--version"], text=True).splitlines()[0],
            "probe_sha256": sha(probe),
            "source_sha256": PARENT_SHA,
            "header_sha256": sha(header),
            "checks": results,
        }
    result = json.dumps(receipt, indent=2)
    (HERE / "census.json").write_text(result + "\n", encoding="utf-8", newline="\n")
    print(result)
    return any(r["exit"] for r in results)


if __name__ == "__main__":
    raise SystemExit(main())
