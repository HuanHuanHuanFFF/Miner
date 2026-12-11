"""Frozen natural-word census. No development, scored, Hard, or holdout inputs."""

from collections import Counter
import _ctypes
import ctypes as ct
from datetime import datetime
import gzip
from hashlib import sha256
import json
from math import lcm
import os
from pathlib import Path
import struct
import subprocess as sp
from tempfile import TemporaryDirectory
from time import perf_counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
RT = ROOT / ".runtime/eik-r01"
PIN = {
    "template.c": "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df",
    "eik.h": "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca",
}
FREEZE = "87759c77133548a18202688459658c00d62064e7b32685ff52b41174e25621bb"
FN = ("exp", "sigmoid", "tanh")
S = 1 << 31
LO, HI = 0x3d000000, 0x41800000
HALF, BLOCK = 1 << 19, 1 << 10
N = HALF // BLOCK
IX = (0, 511, 512, 1023)
PAIRS = [(i, j, IX[j]-IX[i]) for i in range(4) for j in range(i+1, 4)]
D = lcm(*(d for _, _, d in PAIRS))
SCALED = [(i, j, D//d) for i, j, d in PAIRS]
Q = 256
TABLE = (HI-LO) // HALF * 2 * len(FN) * 8
assert (N, D, TABLE) == (512, 267649536, 6912)


def stamp():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def digest(b):
    return sha256(b).hexdigest()


def dump(path, obj):
    (HERE/path).write_bytes((json.dumps(obj, indent=2, ensure_ascii=False)+"\n").encode("utf-8"))


def hx(w):
    return f"{w:08x}"


def close(lib):
    if os.name == "nt":
        _ctypes.FreeLibrary(lib._handle)
    else:
        _ctypes.dlclose(lib._handle)


def compile_reference(temp, opt="-O2"):
    compiler = os.environ.get("CC", "gcc")
    assert all(digest((RT/p).read_bytes()) == h for p, h in PIN.items())
    out = temp/("reference.dll" if os.name == "nt" else "reference.so")
    flags = ["-std=c11", opt, "-ffreestanding", "-fno-builtin", "-shared",
             "-fsanitize=undefined", "-fsanitize-undefined-trap-on-error",
             *([] if os.name == "nt" else ["-fPIC"])]
    env = {**os.environ, **dict.fromkeys(("TMP", "TEMP", "TMPDIR"), str(temp))}
    argv = [compiler, *flags, "-include", str(RT/"eik.h"), str(RT/"template.c"), "-o", str(out)]
    sp.run(argv, cwd=temp, env=env, check=True)
    return ct.CDLL(str(out)), sp.check_output([compiler, "--version"], text=True).splitlines()[0]


def ref_entry(lib, f):
    fn = getattr(lib, "eik_"+f)
    fn.argtypes, fn.restype = [ct.c_uint32], ct.c_uint32
    return fn


def lane_rows():
    for f in FN:
        for s in (0, S):
            for base in range(LO+s, HI+s, 2*HALF):
                yield f, base


def bounds(ys):
    """Both extremal witnesses, exact with denominator D; all six pairs."""
    ls = []
    hs = []
    for i, j, b in SCALED:
        dy = ys[j]-ys[i]
        ls.append(((dy-1)*b, i, j))
        hs.append(((dy+1)*b, i, j))
    return max(ls), min(hs)


def merged(xs):
    l, li = max((p[0][0], k) for k, p in enumerate(xs))
    h, hi = min((p[1][0], k) for k, p in enumerate(xs))
    a, b = max(-32768, -(-l*Q//D)), min(32767, h*Q//D)
    return {"lower": l, "upper": h, "lower_block": li, "upper_block": hi,
            "real_possible": l <= h, "q8_possible": a <= b, "q8_A_range": [a, b]}


def split_possible(xs):
    """Any one input cut; gift entire block containing it (at most one)."""
    def ok_prefix(seq):
        lo, hi = float("-inf"), float("inf")
        okay = [True]
        for (a, _, _), (b, _, _) in seq:
            lo, hi = max(lo, a), min(hi, b)
            okay.append(lo <= hi)
        return okay
    left = ok_prefix(xs)
    right = ok_prefix(reversed(xs))
    x = next((i for i in range(len(xs)) if left[i] and right[len(xs)-i-1]), None)
    return x


def needed_grades(xs):
    """Min interval stabbing, or list of pairwise disjoint witnesses."""
    if bad := [i for i, ((l, _, _), (h, _, _)) in enumerate(xs) if l > h]:
        return {"requires_failure_blocks": bad, "disjoint_blocks": None}
    by_hi = sorted((h, l, i) for i, ((l, _, _), (h, _, _)) in enumerate(xs))
    selected = []
    end = float("-inf")
    for h, l, i in by_hi:
        if l > end:
            selected.append(i)
            end = h
    return {"requires_failure_blocks": [], "disjoint_blocks": selected}


def witness(b, samples, xs, absolute_block):
    (l, i, j), (h, m, n) = xs[absolute_block]
    u = b + BLOCK*absolute_block
    return {"block": hx(u), "words": [hx(u+d) for d in IX],
            "outputs": list(map(hx, samples[absolute_block])),
            "strip": [l, h], "lower_pair": [i, j], "upper_pair": [m, n]}


def analyze(f, b, samples):
    xs = [bounds(ys) for ys in samples]
    halves = [merged(xs[i:i+N]) for i in (0, N)]
    for i, h in enumerate(halves):
        h["base"] = hx(b+i*HALF)
        h["block_local_impossible"] = sum(l[0] > u[0] for l, u in xs[i*N:(i+1)*N])
        if not h["real_possible"]:
            h["certificate"] = [witness(b, samples, xs, i*N+j)
                                for j in sorted({h["lower_block"], h["upper_block"]})]
    grades = needed_grades(xs)
    cut = split_possible(xs)
    # Even after making an arbitrary assignment, the exempt group is uncharged.
    # With one empty interval, remove it before testing stabbing; with 2, no hope.
    bad = grades["requires_failure_blocks"]
    if len(bad) == 1:
        effect = needed_grades(xs[:bad[0]] + xs[bad[0]+1:])
        free_two_gift_one = len(effect["disjoint_blocks"]) <= 2
    else:
        free_two_gift_one = len(bad) == 0 and len(grades["disjoint_blocks"]) <= 3
    assert cut is None or free_two_gift_one
    return {"function": f, "base": hx(b), "halves": halves, "gift_block_cut": cut,
            "two_noncontiguous_with_one_wholly_gifted": free_two_gift_one, **grades}


def main():
    assert digest((HERE/"FREEZE.md").read_bytes()) == FREEZE
    start, timer = stamp(), perf_counter()
    flat = bytearray()
    rows = []
    with TemporaryDirectory(dir=HERE, prefix=".reference-") as p:
        lib, gcc = compile_reference(Path(p))
        try:
            entries = {f: ref_entry(lib, f) for f in FN}
            for f, b in lane_rows():
                oracle = entries[f]
                samples = [tuple(oracle(q+k) for k in IX) for q in range(b, b+2*HALF, BLOCK)]
                for ys in samples:
                    flat.extend(struct.pack("<4I", *ys))
                rows.append(analyze(f, b, samples))
        finally:
            close(lib)
    counter = {f+s: Counter() for f in FN for s in ("+", "-")}
    for row in rows:
        c = counter[row["function"]+("-" if int(row["base"], 16)&S else "+")]
        c["rows"] += 1
        for h in row["halves"]:
            c["halves"] += 1
            c["real_possible_halves"] += h["real_possible"]
            c["q8_possible_halves"] += h["q8_possible"]
            c["empty_blocks"] += h["block_local_impossible"]
        c["rows_impossible_even_arbitrary_cut"] += row["gift_block_cut"] is None
        c["rows_impossible_even_any_assignment_plus_one_gift"] += not row[
            "two_noncontiguous_with_one_wholly_gifted"]
        if row["disjoint_blocks"] is not None:
            c["largest_witness_grade_count"] = max(c["largest_witness_grade_count"],
                                                   len(row["disjoint_blocks"]))
    blob = gzip.compress(flat, mtime=0)
    (HERE/"natural.u32le.gz").write_bytes(blob)
    dump("natural.json", {
        "started": start, "finished": stamp(), "seconds": perf_counter()-timer,
        "proof_scope": "closed strips from fixed four natural words per low-tail block",
        "freeze_sha256": FREEZE, "kit": "5a32428ad4aa23bce737d50a738ace24ddeeed2e",
        "reference_sha256": PIN, "gcc": gcc, "native_calls": len(flat)//4,
        "raw_format": "for exp/sigmoid/tanh, then sign +/-, then increasing raw row and 1024-word block, then offsets [0,511,512,1023]: one little-endian u32 output each; inputs implicit",
        "raw_sha256": digest(flat), "gzip_sha256": digest(blob),
        "slope_endpoint_denominator": D, "summary": counter, "rows": rows,
    })
    print(len(flat)//4, json.dumps(counter))


if __name__ == "__main__":
    main()
