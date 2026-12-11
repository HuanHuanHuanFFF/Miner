"""Run the exact modular row feasibility sweep against both #50 selectors."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

from host import ROOT, OFFICIAL, HERE, PARENT, PARENT_SHA, HEADER_SHA, sha


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    assert sha(PARENT) == PARENT_SHA and sha(OFFICIAL/"eik.h") == HEADER_SHA
    cc = os.environ.get("CC", "gcc")
    data = {}
    with tempfile.TemporaryDirectory(prefix="eik-r05-row-", dir=ROOT/".runtime") as where:
        tmp = Path(where)
        exe = tmp/("run.exe" if os.name == "nt" else "run")
        obj = tmp/"parent.o"
        for mode in (0, 1):
            subprocess.run([
                cc, "-O2", "-std=c11", "-include", str(OFFICIAL/"eik.h"),
                f"-DEIK_SEL={mode}", "-Deik_exp=reference_exp", "-c",
                str(PARENT), "-o", str(obj),
            ], check=True)
            subprocess.run([cc, "-O2", "-std=c11", str(HERE/"exact-row.c"),
                            str(obj), "-o", str(exe)], check=True)
            data[str(mode)] = [
                json.loads(subprocess.check_output([str(exe), str(bits)]))
                for bits in (9, 10, 11, 12)
            ]
    assert data["0"] == data["1"]
    result = {
        "scope": "full exp[-2,-1] #50 output-word census; no benchmark samples; excludes centered wrap, fixes Q/F",
        "reference_sha256": PARENT_SHA, "offline_source_sha256": sha(HERE/"exact-row.c"),
        "both_selectors_identical": True, "results": data["0"],
    }
    text = json.dumps(result, indent=2)+"\n"
    args.output.write_text(text, encoding="ascii", newline="\n")
    print(text, end="")


if __name__ == "__main__":
    main()
