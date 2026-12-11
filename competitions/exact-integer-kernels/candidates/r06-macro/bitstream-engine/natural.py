"""Exact-c independent natural exp(-z) row and finite, sparse incidence proof."""
import _ctypes
import ctypes
from collections import Counter
import gzip
import json
import os
from pathlib import Path
import struct
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

from screen import (HERE, ROOT, START, N, M, R, FIX, hx, digest, dump, incidence_cap,
                    split_caps, stamp)

PIN = {"template.c": "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df",
       "eik.h": "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"}
RT = ROOT/".runtime/eik-r01"
FLOW = HERE/"exp-deltas.u8.gz"


def reference(tmp):
    assert all(digest((RT/path).read_bytes()) == val for path, val in PIN.items())
    assert sys.byteorder == "little"
    gcc = os.getenv("CC", "gcc")
    lib = tmp/("probe.dll" if os.name == "nt" else "probe.so")
    driver = ("void read_exp(uint32_t *p) {\n"
              "    for(uint32_t t=0;t<1048576;t++) p[t]=eik_exp(0xbf800000u+t);\n}\n")
    flags = ["-std=c11", "-O2", "-ffreestanding", "-fno-builtin", "-shared",
             "-fsanitize=undefined", "-fsanitize-undefined-trap-on-error"]
    if os.name != "nt":
        flags.append("-fPIC")
    env = {**os.environ, **dict.fromkeys(("TMP", "TEMP", "TMPDIR"), str(tmp))}
    args = [gcc, *flags, "-include", str(RT/"eik.h"), str(RT/"template.c"), "-x", "c",
            "-", "-o", str(lib)]
    sp.run(args, input=driver.encode(), env=env, cwd=tmp, check=True, timeout=25)
    obj = ctypes.CDLL(str(lib))
    ys = (ctypes.c_uint32 * R)()
    try:
        read = obj.read_exp
        read.argtypes, read.restype = [ctypes.POINTER(ctypes.c_uint32)], None
        read(ys)
    finally:
        if os.name == "nt":
            _ctypes.FreeLibrary(obj._handle)
        else:
            _ctypes.dlclose(obj._handle)
    return tuple(ys), {"version": sp.check_output([gcc, "--version"], env=env, cwd=tmp, text=True,
                                                   timeout=10).splitlines()[0],
                      "flags": flags, "exact_c_pins": PIN, "driver": driver}


def adjacent(a, b):
    assert len(a) == len(b) > 0
    c = Counter(y-x for x, y in zip(a, b, strict=True))
    assert max(c)-min(c) < M-2  # no two ordinary extremes adjacent modulo M
    return max(t+c.get(d+1, 0) for d, t in c.items())


def finite(ys, k):
    result, witness = [], None
    for i in range(64):
        slots, sparse = 0, 0
        for x in range(i, N, 64):
            a = ys[x*N:(x+1)*N]
            for y in range(x+64, N, 64):
                b = ys[y*N:(y+1)*N]
                d = y-x
                # Pair m' = m+d with l'=(l-d) mod N independently on each stretch.
                left = adjacent(a[:d], b[-d:])
                right = adjacent(a[d:], b[:-d])
                c, e = split_caps(d, k)
                assert left <= c and right <= e
                slots += left+right
                sparse += c+e
                if x == 0 and y == 512:
                    points = [0, d-1, d*N+N-d, d*N+N-1]
                    diff = ys[points[3]]-ys[points[1]]-ys[points[2]]+ys[points[0]]
                    assert diff % M not in (0, 1, M-1)
                    witness = {"points": [[hx(START+p), hx(ys[p])] for p in points],
                               "difference_of_differences": diff, "d": d,
                               "left_max": left, "right_max": right}
        result.append({"i": i, "pairs": slots, "pairs_curvature": sparse,
                       "hits": incidence_cap(16, slots)})
    return {"hit_cap_64_disjoint_groups": sum(x["hits"] for x in result),
            "m_pairs": 64*16*15//2, "groups": result, "witness": witness}


def restore():
    b = gzip.decompress(FLOW.read_bytes())
    out = [struct.unpack("<I", b[:4])[0]]
    for a in b[4:]:
        out.append(out[-1]-a)
    assert len(out) == R
    return tuple(out)


def main():
    start = stamp()
    s = (HERE/"screen.json").read_bytes()
    geom = json.loads(s)
    assert digest((HERE/"FREEZE.md").read_bytes()) == FIX == geom["freeze_sha256"]
    seg, = next(r["segments"] for r in geom["rows"]
                if r["function"] == "exp" and r["base"] == hx(START))
    with TemporaryDirectory(dir=HERE) as tmp:
        ys, source = reference(Path(tmp))
    end_ref = stamp()
    b = struct.pack("<I", ys[0])+bytes(x-y for x, y in zip(ys, ys[1:]))
    FLOW.write_bytes(gzip.compress(b, mtime=0))
    assert restore() == ys
    data = finite(ys, seg["curvature_down_q96"])
    dump("natural.json", {"start": start, "exact_c_done": end_ref, "finish": stamp(),
          "screen_sha256": digest(s), "script_sha256": digest(Path(__file__).read_bytes()),
          "function": "exp", "first": hx(START), "count": len(ys), "source": source,
          "raw_u32le_sha256": digest(struct.pack("<"+"I"*R, *ys)),
          "delta_stream_sha256": digest(FLOW.read_bytes()), **data})
    print(start, end_ref, stamp(), data["witness"], data["hit_cap_64_disjoint_groups"])


if __name__ == "__main__":
    main()
