"""GCC UB-trap and fixed exact-c comparison, no official seed inputs."""

import argparse
import ctypes as ct
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import tempfile
from time import monotonic

from synth import ROOT, generate

CHECK = r"""
uint32_t exp_triangle_probe(uint32_t);
uint32_t eik_exp(uint32_t);

uint32_t sweep(uint32_t start, uint32_t end, uint32_t step, uint32_t stats[2])
{
    for (uint32_t w = start; w < end; w += step) {
        uint32_t y = exp_triangle_probe(w);
        ++stats[0];
        if (y) {
            ++stats[1];
            if (y != eik_exp(w)) return w;
        }
    }
    return 0;
}
"""


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("result", type=Path)
    p.add_argument("--full-one-binade", action="store_true")
    args = p.parse_args()
    paths = ROOT / ".runtime/eik-r01"
    header, ref = paths / "eik.h", paths / "template.c"
    assert sha256(header.read_bytes()).hexdigest() == "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
    assert sha256(ref.read_bytes()).hexdigest() == "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"
    clock = monotonic()
    cc = os.environ.get("CC", "gcc")
    flags = [
        "-std=c11", "-O2", "-ffreestanding", "-fno-builtin", "-ftrivial-auto-var-init=zero",
        "-fsanitize=undefined", "-fsanitize-undefined-trap-on-error", "-ftrapv",
    ]
    with tempfile.TemporaryDirectory(prefix="eik-r06-exp-", dir=ROOT / ".runtime") as tmp:
        build = Path(tmp)
        c, check = build / "generated.c", build / "check.c"
        d = generate(c)
        check.write_text(CHECK, encoding="ascii")
        lib = build / ("exp.dll" if os.name == "nt" else "exp.so")
        cmd = [cc, *flags, "-shared", "-static-libgcc", "-include", str(header),
               str(c), str(check), str(ref), "-o", str(lib)]
        subprocess.run(cmd, cwd=build, check=True, timeout=45)
        cffi = ct.CDLL(str(lib))
        cffi.sweep.argtypes = [ct.c_uint32, ct.c_uint32, ct.c_uint32, ct.POINTER(ct.c_uint32)]
        cffi.sweep.restype = ct.c_uint32
        rows = []
        for sign in (0, 1 << 31):
            for e in (-1, 0, 1, 2):
                a = sign + ((127 + e) << 23)
                step = 1 if args.full_one_binade and e == 0 else 257
                counts = (ct.c_uint32 * 2)()
                bad = cffi.sweep(a, a + (1 << 23), step, counts)
                rows.append({
                    "sign": bool(sign), "e": e, "step": step, "n": counts[0],
                    "accepted": counts[1], "missed": counts[0] - counts[1],
                    "first_wrong": hex(bad) if bad else None,
                })
                if bad:
                    break
        if os.name == "nt":
            from _ctypes import FreeLibrary
            FreeLibrary(cffi._handle)
    report = {
        "scope": "compiled correctness probe; no fallback and no official score",
        "source": d,
        "gcc": subprocess.check_output([cc, "--version"], text=True).splitlines()[0],
        "gcc_flags": flags,
        "exact_reference_sha256": sha256(ref.read_bytes()).hexdigest(),
        "seconds": round(monotonic() - clock, 3),
        "domains": rows,
    }
    args.result.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(report)
    return int(any(r["first_wrong"] for r in rows))


if __name__ == "__main__":
    raise SystemExit(main())
