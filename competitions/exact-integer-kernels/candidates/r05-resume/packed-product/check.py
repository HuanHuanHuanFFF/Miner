"""Native diagnostic, without an EIK evaluation seed or checking outside this route."""
import argparse
import hashlib
import json
import os
import subprocess
import tempfile
from pathlib import Path
from time import perf_counter

DIR = Path(__file__).resolve().parent
ROOT = DIR.parents[4]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check(stem, full_exact):
    header = ROOT / ".runtime/eik-r01/eik.h"
    exact = ROOT / ".runtime/eik-r01/template.c"
    parent = DIR.parents[1] / "r03-90m/analysis/public-champion-50.c"
    refs = {
        header: "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca",
        exact: "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df",
        parent: "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3",
    }
    for p, h in refs.items():
        assert sha(p) == h, p
    c = DIR / f"{stem}.c"
    record, key = ("generate.json", "packed_exp_c_sha256") if stem == "packed_exp" else (f"{stem}.json", "sha256")
    assert json.loads((DIR / record).read_text())[key] == sha(c)
    cc = os.environ.get("CC", "gcc")
    flags = ["-std=c11", "-O2", "-ftrapv", "-fno-strict-aliasing"]
    version = subprocess.check_output([cc, "--version"], text=True).splitlines()[0]
    with tempfile.TemporaryDirectory(dir=DIR, prefix="native-") as td:
        env = os.environ | {"TEMP": td, "TMP": td, "TMPDIR": td}
        obj = Path(td)

        def build(src, name, *more, eik=True):
            out = obj / name
            args = ["-include", str(header)] if eik else []
            subprocess.run([cc, *flags, *args, *more, "-c", str(src), "-o", str(out)],
                           cwd=DIR, env=env, check=True, timeout=60)
            return str(out)

        def renamed(prefix):
            return [f"-Deik_{fn}={prefix}_{fn}" for fn in ("exp", "tanh", "sigmoid")]

        objects = [
            build(exact, "exact.o", *renamed("exact")),
            build(parent, "p50s0.o", *renamed("p50_0"), "-Dp50_0_exp=p50_exp0", "-DEIK_SEL=0"),
            build(parent, "p50s1.o", *renamed("p50_1"), "-Dp50_1_exp=p50_exp1", "-DEIK_SEL=1"),
            build(c, "probe.o", "-Wall", "-Wextra", "-Werror"),
            build(DIR / "check.c", "check.o", "-Wall", "-Wextra", "-Werror",
                  *(["-DFULL_EXACT"] if full_exact else []), eik=False),
        ]
        exe = str(obj / ("check.exe" if os.name == "nt" else "check"))
        subprocess.run([cc, *objects, "-o", exe], cwd=DIR, env=env, check=True, timeout=30)
        start = perf_counter()
        data = json.loads(subprocess.check_output([exe], cwd=DIR, env=env, timeout=120))
        data["elapsed_exe_seconds"] = round(perf_counter() - start, 3)
    data |= {
        "compiler": version, "flags": flags,
        "candidate_sha256": sha(c), "host_driver_sha256": sha(DIR / "check.c"),
        "references": {p.name: h for p, h in refs.items()},
        "scope": ("enumerated research domain vs #50 and exact-c; not official fullcheck" if full_exact
                  else "enumerated research domain vs #50 and independent exact-c grid; not official fullcheck"),
        "differences": 0,
    }
    receipt = json.dumps(data, indent=2) + "\n"
    output_name = "check" if stem == "packed_exp" else f"check-{stem}"
    if full_exact:
        output_name += "-full-exact"
    (DIR / f"{output_name}.json").write_bytes(receipt.encode("ascii"))
    print(receipt, end="")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--candidate", choices=("packed_exp", "center-b11", "center-b12",
                                           "phase-b11", "phase-b12"), default="packed_exp")
    p.add_argument("--full-exact", action="store_true")
    opts = p.parse_args()
    check(opts.candidate, opts.full_exact)
