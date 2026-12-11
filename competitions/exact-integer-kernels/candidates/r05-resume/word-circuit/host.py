"""Genuine integer C, UB trap and independent source-checked native oracles."""

import argparse
from contextlib import contextmanager
import ctypes
import json
import os
from pathlib import Path
import subprocess
import tempfile

from research import HERE, REFS, generate, read_ref, sha


CC = os.environ.get("CC", "gcc")
CFLAGS = ["-std=c11", "-O2", "-ffreestanding", "-fno-builtin",
          "-include", str(read_ref("header"))]
TRAP = ["-fsanitize=undefined", "-fsanitize-undefined-trap-on-error"]
RENAMES = [f"-Deik_{name}=ref_{name}" for name in ("sigmoid", "tanh", "exp")]


def checked_c():
    src, _, _ = generate()
    p = HERE/"circuits.c"
    assert p.read_bytes() == src.encode("ascii"), "regenerate circuits.c"
    return p


@contextmanager
def work_area():
    with tempfile.TemporaryDirectory(prefix=".wc-", dir=HERE) as td:
        work = Path(td)
        env = {**os.environ, "TEMP": str(work), "TMP": str(work), "TMPDIR": str(work)}
        yield work, env


def cc(args, work, env):
    return subprocess.run([CC, *args], cwd=work, env=env,
                          check=True, capture_output=True, text=True)


@contextmanager
def native(work, env, key, functions, selector=None, probe=None):
    if key == "probe" or key == "closure":
        source, args = checked_c() if probe is None else probe, TRAP
    else:
        source, args = read_ref(key), []
        if selector is not None:
            args = [f"-DEIK_SEL={selector}"]
    out = work/(key.strip("#") + ("" if selector is None else f"-{selector}") +
                (".dll" if os.name == "nt" else ".so"))
    cc([*CFLAGS, *args, "-shared", str(source), "-o", str(out)], work, env)
    lib = ctypes.CDLL(str(out))
    try:
        fs = {}
        for f in functions:
            fn = getattr(lib, f)
            fn.argtypes = [ctypes.c_uint32]
            fn.restype = ctypes.c_uint32
            fs[f] = fn
        yield fs
    finally:
        if os.name == "nt":
            import _ctypes
            _ctypes.FreeLibrary(lib._handle)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--quick", action="store_true", help="omit exhaustive #50 active-binade comparisons")
    p.add_argument("--synth", action="store_true", help="also compile/check the three selected tree circuits")
    a = p.parse_args()
    src = checked_c()
    _, _, proof = generate()
    assert f'0x{proof["tanh_pair_end_exclusive"]}u' in (HERE/"check.c").read_text()
    out = {"seed": None, "source_sha256": sha(src.read_bytes()), "references": [],
           "cflags": CFLAGS[:-1] + ["eik.h"], "candidate_undefined_behavior_flags": TRAP,
           "notes": "Counts are comparisons including possible overlapping word sets, not distinct words."}
    inputs = [str(src)]
    if a.synth:
        s = HERE/"synthesized.c"
        out["synthesized_source_sha256"] = sha(s.read_bytes())
        assert out["synthesized_source_sha256"] == json.loads((HERE/"synth-receipt.json").read_text())["c_sha256"]
        inputs += ["-DWC_SYNTH_CHECK", str(s)]
    with work_area() as (work, env):
        out["gcc"] = cc(["--version"], work, env).stdout.splitlines()[0]
        for key, selector in (("exact-c", None), ("#50", 0), ("#50", 1)):
            ref, obj = read_ref(key), work/"ref.o"
            define = [] if selector is None else [f"-DEIK_SEL={selector}"]
            cc([*CFLAGS, *define, *RENAMES, "-c", str(ref), "-o", str(obj)], work, env)
            exe = work/"check.exe"
            cc([*CFLAGS, *TRAP, str(HERE/"check.c"), *inputs, str(obj), "-static",
                "-o", str(exe)], work, env)
            full = key == "#50" and not a.quick
            r = subprocess.run([str(exe), "full" if full else "grid"], check=True,
                               cwd=work, env=env, capture_output=True, text=True)
            out["references"].append(dict(name=key, sha256=REFS[key][1],
                                       selector=selector, exhaustive_nontrivial_binades=full,
                                       **json.loads(r.stdout)))
    dst = HERE/f"host{'-synth' if a.synth else ''}-{'quick' if a.quick else 'receipt'}.json"
    payload = json.dumps(out, indent=2)+"\n"
    dst.write_text(payload, encoding="ascii", newline="\n")
    print(payload, end="")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as e:
        print(e.stdout, e.stderr, sep="\n")
        raise
