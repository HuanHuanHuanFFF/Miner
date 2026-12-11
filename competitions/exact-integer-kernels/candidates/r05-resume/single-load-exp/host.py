"""Compile and exhaustively check each accepted word against a pinned reference."""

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
OFFICIAL = ROOT / ".runtime/eik-r01"
PARENT = HERE.parents[1] / "r03-90m/analysis/public-champion-50.c"
TEMPLATE_SHA = "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"
HEADER_SHA = "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("out", type=Path)
    ap.add_argument("--bits", type=int, default=10)
    ap.add_argument("--center-curve", action="store_true")
    ap.add_argument("--refine", action="store_true")
    ap.add_argument("--exact", action="store_true")
    args = ap.parse_args()
    assert sha(OFFICIAL / "eik.h") == HEADER_SHA
    gcc = os.environ.get("CC", "gcc")
    flags = [gcc, "-O2", "-std=c11", "-ffreestanding", "-fno-builtin",
             "-include", str(OFFICIAL / "eik.h")]
    checks = []
    references = ([("exact-c", OFFICIAL/"template.c", TEMPLATE_SHA, ())]
                  if args.exact else
                  [(f"parent-{s}", PARENT, PARENT_SHA, (f"-DEIK_SEL={s}",)) for s in (0, 1)])
    with tempfile.TemporaryDirectory(prefix="eik-r05-one-load-", dir=ROOT/".runtime") as td:
        path = Path(td)
        source = path/"probe.inc"
        generated = path/"proof.json"
        args_build = [sys.executable, "-B", str(HERE/"build.py"), str(source), str(generated),
                      "--bits", str(args.bits)]
        if args.center_curve:
            args_build.append("--center-curve")
        if args.refine:
            args_build.append("--refine")
        subprocess.run(args_build, check=True)
        for name, ref, expected, options in references:
            assert sha(ref) == expected
            obj = path/"ref.o"
            exe = path/("check.exe" if os.name == "nt" else "check")
            subprocess.run(flags + list(options) + ["-Deik_exp=reference_exp",
                          "-Deik_tanh=reference_tanh", "-Deik_sigmoid=reference_sigmoid",
                          "-c", str(ref), "-o", str(obj)], check=True)
            subprocess.run(flags + ["-fsanitize=undefined", "-fsanitize-undefined-trap-on-error",
                          "-I", str(path), '-DEIK_R05_PROBE="probe.inc"', str(HERE/"check.c"),
                          str(obj), "-o", str(exe)], check=True)
            proc = subprocess.run([str(exe)], capture_output=True, text=True)
            checks.append({
                "reference": name, "reference_sha256": expected, "exit": proc.returncode,
                "result": json.loads(proc.stdout) if proc.stdout else None,
                "stderr": proc.stderr,
            })
        receipt = {
            "scope": "accepted words only; GCC UB trap probe, not official target scoring or whole gate",
            "validated_probe_sha256": sha(source), "header_sha256": HEADER_SHA,
            "proof": json.loads(generated.read_bytes()), "checks": checks,
        }
    text = json.dumps(receipt, indent=2) + "\n"
    args.out.write_text(text, encoding="utf-8", newline="\n")
    print(text, end="")
    return any(c["exit"] != 0 for c in checks)


if __name__ == "__main__":
    raise SystemExit(main())
