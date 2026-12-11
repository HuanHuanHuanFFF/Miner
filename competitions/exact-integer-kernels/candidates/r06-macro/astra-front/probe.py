"""Natural RNE evidence; no development or scoring inputs."""
from collections import Counter
import _ctypes
import ctypes
from datetime import datetime
from functools import lru_cache
import gzip
from hashlib import sha256
from itertools import combinations
import json
import os
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter


HERE = Path(__file__).resolve().parent
RT = HERE.parents[4] / ".runtime/eik-r01"
PIN = {"eik.h": "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca",
       "template.c": "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"}
FREEZE = "94e495114ffa89b5598e9c35ab25d318ca03b4d873d61eff29a859992b569763"
FN = ("exp", "sigmoid", "tanh")
LO, HI, ROW = 0x3d000000, 0x41800000, 1 << 20
RES = (1, 4, 9, 0)  # k*k mod 16, k = 1..4
G = range(16)
PAIRS = list(combinations(G, 2))
STRIPES = [[(s*(k+(i<<14))) % 65536 for i in range(4)]
           for k in range(1, 5) for s in (1, -1)]


def digest(b):
    return sha256(b).hexdigest()


def save(name, obj):
    (HERE / name).write_bytes((json.dumps(obj, indent=2) + "\n").encode())


def stamp():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def build(temp):
    cc = os.environ.get("CC", "gcc")
    assert all(digest((RT/n).read_bytes()) == h for n, h in PIN.items())
    lib = temp/("oracle.dll" if os.name == "nt" else "oracle.so")
    args = ["-std=c11", "-O2", "-ffreestanding", "-fno-builtin", "-shared",
            "-fsanitize=undefined", "-fsanitize-undefined-trap-on-error"]
    if os.name != "nt":
        args.append("-fPIC")
    env = {**os.environ, **dict.fromkeys(("TMP", "TEMP", "TMPDIR"), str(temp))}
    subprocess.run([cc, *args, "-include", str(RT/"eik.h"), str(RT/"template.c"), "-o",
                    str(lib)], cwd=temp, env=env, check=True)
    return ctypes.CDLL(str(lib)), {
        "cc": subprocess.check_output([cc, "--version"], text=True, env=env, cwd=temp).splitlines()[0],
        "flags": args, "source_sha256": PIN}


@lru_cache(maxsize=5000)
def independent(graph, bits):
    if not bits:
        return 0
    v = bits.bit_length()-1
    rest = bits ^ (1 << v)
    take = 1 + independent(graph, rest & ~graph[v])
    if not (graph[v] & rest):
        return take
    return max(take, independent(graph, rest))


def graph_of(edges):
    out = [0]*16
    for i, (a, b) in enumerate(PAIRS):
        if (edges >> i) & 1:
            out[a] |= 1 << b
            out[b] |= 1 << a
    return tuple(out)


def certify(words):
    """Rows of y[gauge sample][q]; every rejection is a necessary condition."""
    edges = 0
    sub = (1 << 64)-1
    bits = 65535
    for k, residue in enumerate(RES):
        pos, neg = words[2*k], words[2*k+1]
        # For +r and -r at q and q', opposite slopes of (w*w)>>16 mod 2^16.
        # If both labels active, each pair's rank sum is constant up to floor carry.
        joint = [[(x+y) & 255 for x, y in zip(u, v)] for u, v in zip(pos, neg)]
        for i, (a, b) in enumerate(PAIRS):
            if (edges >> i) & 1:
                continue
            s, t = a ^ residue, b ^ residue
            if any(((y[s]-y[t]+1) & 255) > 2 for y in joint):
                edges |= 1 << i
        # Each four-point cross lives in *one* (q, residue) cell.
        for q in G:
            for group in (pos, neg):
                x, y, z, t = (line[q] for line in group)
                if ((x-y-z+t+1) & 63) > 2:
                    bits &= ~(1 << (q ^ residue))
                    sub &= ~(1 << (16*k+q))
    graph = graph_of(edges)
    return dict(edge_mask=f"{edges:030x}", pair_max=independent(graph, 65535),
                live=f"{bits:04x}", independent_cells=f"{sub:016x}",
                both_max=independent(graph, bits))


def main():
    assert FREEZE == digest((HERE/"FREEZE.md").read_bytes())
    start, t0 = stamp(), perf_counter()
    data, rows = bytearray(), []
    assert len(set(sum(STRIPES, []))) == 32
    with TemporaryDirectory(dir=HERE) as tmp:
        oracle, kit = build(Path(tmp))
        try:
            for f in FN:
                ref = getattr(oracle, "eik_"+f)
                ref.argtypes, ref.restype = [ctypes.c_uint32], ctypes.c_uint32
                for sign in [0, 1 << 31]:
                    for b in range(LO+sign, HI+sign, ROW):
                        ys = [[[ref(b+(q << 16)+r) for q in G] for r in stripe] for stripe in STRIPES]
                        data += struct.pack("<512I", *(x for group in ys for line in group for x in line))
                        rows.append(dict(fn=f, base=f"{b:08x}", **certify(ys)))
        finally:
            if os.name == "nt":
                _ctypes.FreeLibrary(oracle._handle)
            else:
                _ctypes.dlclose(oracle._handle)
    assert len(rows) == 432 and len(data) == 4*221184
    (HERE/"ranks.u32le.gz").write_bytes(gzip.compress(data, mtime=0))
    summary = {}
    for name in (*FN, "all"):
        subset = [r for r in rows if r["fn"] == name or name == "all"]
        summary[name] = dict(
            rows=len(subset), blocked_pairs=sum(int(r["edge_mask"], 16).bit_count() for r in subset),
            sum_pair_max=sum(r["pair_max"] for r in subset),
            live_bits=sum(int(r["live"], 16).bit_count() for r in subset),
            live_cells=sum(int(r["independent_cells"], 16).bit_count() for r in subset),
            both_max=sum(r["both_max"] for r in subset),
            both_hist=dict(sorted(Counter(r["both_max"] for r in subset).items())))
    save("screen.json", dict(freeze_sha256=FREEZE, oracle=kit, start=start, end=stamp(),
         wall_seconds=round(perf_counter()-t0, 3), natural_words=len(data)//4,
         order="rows in order, stripe index, r index, q 0..15", stripes=STRIPES,
         plain_sha256=digest(data), summary=summary, rows=rows))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
