"""Run the frozen seedless workload once per selector, with both #50 controls."""

import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path
from time import perf_counter

from build import HERE, INPUTS, PUBLIC_50, generate, json_write, sha, sub

HEADER = HERE.parents[5] / ".runtime/eik-r01/eik.h"
HEADER_SHA = "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
DRIVER = HERE.parent / "check.c"
DRIVER_SHA = "3d78584ee869ce5887ed7478599935a928f5d9eae8334aa27a567ec97a221e28"
FLAGS = ["-std=c11", "-O2", "-ffreestanding", "-fno-builtin",
         "-ftrivial-auto-var-init=zero", "-fsanitize=undefined",
         "-fsanitize-undefined-trap-on-error", "-ftrapv"]
EXPECTED = {"sigmoid": 213459042, "tanh": 152633444, "exp": 280567906, "total": 646660392}
PAIRS = ("base_fixed:public50", "prune:public50", "cfg:public50", "prune:base_fixed", "cfg:base_fixed")


def source_paths():
    assert sha(HEADER.read_bytes()) == HEADER_SHA
    refs = {"base": PUBLIC_50}
    for label, raw in generate().items():
        path = HERE / INPUTS[label][2]
        assert path.read_bytes() == raw, f"regenerate {path}"
        refs[label] = path
    return refs


def driver_bytes():
    raw = DRIVER.read_bytes()
    assert sha(raw) == DRIVER_SHA
    s = raw.decode("ascii").replace("\r\n", "\n")
    s = sub(s, "PROTO(base);\n", "PROTO(base);\nPROTO(base_fixed);\n")
    s = sub(s, '    equal(prune_##fn(w),y,w,i,"prune"); \\\n'
               '    equal(cfg_##fn(w),y,w,i,"outlined"); \\\n',
            '    uint32_t b=base_fixed_##fn(w), p=prune_##fn(w), q=cfg_##fn(w); \\\n'
            '    equal(b,y,w,i,"base-fixed vs public #50"); \\\n'
            '    equal(p,y,w,i,"prune vs public #50"); \\\n'
            '    equal(q,y,w,i,"cfg vs public #50"); \\\n'
            '    equal(p,b,w,i,"prune vs base-fixed"); \\\n'
            '    equal(q,b,w,i,"cfg vs base-fixed"); \\\n')
    return s.encode("ascii")


def invoke(argv, work, *, capture=False, timeout=60):
    tmp = str(work)
    env = os.environ | {k: tmp for k in ("TEMP", "TMP", "TMPDIR")}
    ret = subprocess.run([str(a) for a in argv], cwd=work, env=env, check=True,
                         stdout=subprocess.PIPE if capture else None, timeout=timeout)
    return ret.stdout


def run(sel):
    refs = source_paths()
    hashes = {k: sha(p.read_bytes()) for k, p in refs.items()}
    driver = driver_bytes()
    cc = os.environ.get("CC", "gcc")
    gcc = subprocess.check_output([cc, "--version"], text=True).splitlines()[0]
    with tempfile.TemporaryDirectory(dir=HERE, prefix=f"work-{sel}-") as tmp:
        work = Path(tmp)
        src = work / "driver.c"
        src.write_bytes(driver)
        objects = []
        for label, path in refs.items():
            obj = work / f"{label}.o"
            names = [f"-Deik_{fn}={label}_{fn}" for fn in ("sigmoid", "tanh", "exp")]
            invoke([cc, *FLAGS, f"-DEIK_SEL={sel}", *names, "-include", HEADER, "-c", path, "-o", obj], work)
            objects.append(obj)
        exe = work / "check.exe"
        invoke([cc, *FLAGS, src, *objects, "-o", exe], work)
        start = perf_counter()
        counts = json.loads(invoke([exe], work, capture=True, timeout=180))
        seconds = round(perf_counter() - start, 3)
    assert counts == EXPECTED, counts
    per_pair = {k: v // 2 for k, v in counts.items()}
    rec = {"selector": sel, "gcc": gcc, "flags": FLAGS, "sources_sha256": hashes,
           "header_sha256": HEADER_SHA, "original_driver_sha256": DRIVER_SHA,
           "adapted_driver_sha256": sha(driver), "comparison_pairs": PAIRS,
           "comparisons_per_pair": per_pair, "comparisons_total": per_pair["total"] * len(PAIRS),
           "original_harness_cfg_and_prune_vs_public50": counts, "traps": 0, "mismatches": 0,
           "native_exe_seconds": seconds,
           "scope": "Same seedless frozen inputs for all four sources; not proof of C bounds or the official gate."}
    json_write(f"check-selector-{sel}.json", rec)
    print(f"selector {sel}: {rec['comparisons_total']:,} checks, 0 mismatches, 0 traps ({seconds:.3f}s)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("selector", nargs="?", choices=(0, 1), type=int)
    which = parser.parse_args().selector
    for selector in ((0, 1) if which is None else (which,)):
        run(selector)
