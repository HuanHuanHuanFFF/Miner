"""Exhaustive #50 check, plus a smaller independent exact-c check."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from build import HERE, PARENT_SHA


ROOT = HERE.parents[4]
HEADER = ROOT/".runtime/eik-r01/eik.h"
PARENT = HERE.parents[1]/"r03-90m/analysis/public-champion-50.c"
TEMPLATE = ROOT/".runtime/eik-r01/template.c"
HEADER_SHA = "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
TEMPLATE_SHA = "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--fixed", action="store_true")
    args = p.parse_args()
    assert sha(HEADER) == HEADER_SHA and sha(PARENT) == PARENT_SHA and sha(TEMPLATE) == TEMPLATE_SHA
    gcc = os.environ.get("CC", "gcc")
    flags = [gcc, "-std=c11", "-O2", "-ffreestanding", "-fno-builtin", "-include", str(HEADER)]
    rows = []
    with tempfile.TemporaryDirectory(prefix="eik-r05-wide-rank-", dir=ROOT/".runtime") as where:
        work = Path(where)
        probe = work/"probe.inc"
        build_receipt = work/"build.json"
        opts = [sys.executable, "-B", str(HERE/"build.py"), str(probe), str(build_receipt)]
        if args.fixed:
            opts.append("--fixed")
        subprocess.run(opts, check=True)
        for key, source, opts, sparse in (
            ("parent-0", PARENT, ["-DEIK_SEL=0"], False),
            ("parent-1", PARENT, ["-DEIK_SEL=1"], False),
            ("exact-c", TEMPLATE, [], True),
        ):
            obj, exe = work/"ref.o", work/("check.exe" if os.name == "nt" else "check")
            subprocess.run(flags + opts + ["-Deik_tanh=reference_tanh", "-Deik_exp=reference_exp",
                           "-Deik_sigmoid=reference_sigmoid", "-c", str(source), "-o", str(obj)], check=True)
            subprocess.run(flags + ["-fsanitize=undefined", "-fsanitize-undefined-trap-on-error",
                           f"-DEIK_R05_SPARSE={int(sparse)}", '-DEIK_R05_PROBE="probe.inc"',
                           "-I", str(work), str(HERE/"check.c"), str(obj), "-o", str(exe)], check=True)
            r = subprocess.run([str(exe)], capture_output=True, text=True)
            rows.append({
                "reference": key, "reference_sha256": sha(source), "sparse": sparse,
                "exit": r.returncode, "stderr": r.stderr,
                "result": json.loads(r.stdout) if r.stdout else None,
            })
        data = {"scope": "GCC UB trap probe and reference differential, not official scoring or whole gate",
                "header_sha256": HEADER_SHA, "build": json.loads(build_receipt.read_bytes()),
                "checks": rows}
    payload = json.dumps(data, indent=2) + "\n"
    args.out.write_text(payload, encoding="utf-8", newline="\n")
    print(payload, end="")
    return any(r["exit"] != 0 for r in rows)


if __name__ == "__main__":
    raise SystemExit(main())
