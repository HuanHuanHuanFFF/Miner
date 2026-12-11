"""Native differential including every natural input in the frozen band."""
from collections import defaultdict
from contextlib import contextmanager
import ctypes as ct
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import subprocess as sp
from tempfile import TemporaryDirectory
from time import monotonic
from zipfile import ZipFile

from design import HERE, NAMES, LO, SIGN, sha, save

KIT = HERE.parents[4]/".runtime/eik-r01"
DEV = HERE.parents[1]/"r05-resume/measurement/artifact-48755072668.zip"
PINS = {"eik.h": "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca",
        "template.c": "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"}
FN = ("exp", "sigmoid", "tanh")
ARCH = ("rv32im", "thumbv6m")
FLAGS = ["-std=c11", "-O2", "-ffreestanding", "-fno-builtin", "-fsanitize=undefined",
         "-fsanitize-undefined-trap-on-error", "-fPIC", "-shared"]


def dev():
    assert sha(DEV) == "23fca8599904704734047723a341e658d65b3854d9b1a923ad7e14457e43c1df"
    with ZipFile(DEV) as z:
        m, b = [z.read("r05-public-portfolio"+s) for s in (".json", ".jsonl.gz")]
    meta = json.loads(m)
    assert meta["source_sha256"]["50"] == "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
    assert sha256(b).hexdigest() == meta["raw_sha256"]
    lanes = defaultdict(dict)
    for a, f, w, y, costs in map(json.loads, gzip.decompress(b).splitlines()):
        assert int(w,16) not in lanes[a,f]
        lanes[a,f][int(w,16)] = int(y,16), costs["50"]
    for f in FN:
        assert list(lanes[ARCH[0],f]) == list(lanes[ARCH[1],f])
    assert len(lanes) == 6 and all(len(d) == 6728 for d in lanes.values())
    return lanes, meta


def source():
    return ((HERE/"core.c").read_bytes().replace(b"/* BANK */", (HERE/"bank.inc").read_bytes())
            + b"\n" + (HERE/"verify.c").read_bytes())


def design():
    d = json.loads((HERE/"design.json").read_bytes())
    for n, k in (("design.py","driver"), ("rows.bin","table"),
                 ("bank.inc","include"), ("FREEZE.md","freeze")):
        assert sha(n) == d[k+"_sha256"]
    return d


@contextmanager
def native():
    import _ctypes
    assert all(sha(KIT/n) == h for n,h in PINS.items())
    with TemporaryDirectory(dir=HERE) as tmp:
        path = Path(tmp)
        dll = path/("host.dll" if os.name == "nt" else "host.so")
        (path/"host.c").write_bytes(source())
        sp.run(["gcc", *FLAGS, "-include", str(KIT/"eik.h"), "host.c", str(KIT/"template.c"),
                "-o", str(dll)], cwd=tmp, env=os.environ | dict.fromkeys(("TEMP","TMP","TMPDIR"), tmp),
               timeout=45, check=True)
        lib = ct.CDLL(str(dll))
        try:
            u = ct.c_uint32
            for sym in ("one","closed","span",*["eik_"+f for f in FN]):
                call = getattr(lib, sym)
                call.restype = u
                call.argtypes = {"one":[u,u,u], "closed":[u,u], "span":[u,ct.POINTER(u)]}.get(sym,[u])
            yield lib
        finally:
            (_ctypes.FreeLibrary if os.name == "nt" else _ctypes.dlclose)(lib._handle)


def main():
    start = monotonic()
    design_doc = design()
    out = {"sources": {n:sha(n) for n in ("design.json","core.c","verify.c","check.py")},
           "source_test_tu_sha256": sha256(source()).hexdigest(), "flags": FLAGS,
           "oracle": PINS, "gcc": sp.check_output(["gcc","--version"]).decode().splitlines()[0],
           "platform": platform.platform(), "python": platform.python_version()}
    lane = {}
    with native() as lib:
        for g, name in enumerate([*NAMES[:4],"tanh+","tanh-"]):
            counts = (ct.c_uint32*3)()
            fail = lib.span(g, counts)
            assert not fail, (g, hex(fail))
            k, m = design_doc["by_chart"][NAMES[min(g,4)]][:2]
            assert list(counts) == [(1<<22)-k,k-m,m]
            lane[name] = list(counts)
            print(name, list(counts), flush=True)
        history, meta = dev()
        trace = []
        for f,name in enumerate(FN):
            ref = getattr(lib, "eik_"+name)
            for w,(y,_) in history[ARCH[0],name].items():
                assert y == history[ARCH[1],name][w][0] == ref(w) == lib.closed(w,f)
                mode = next((k for k in (1,2,3) if lib.one(w,f,k)), 0)
                assert bool(mode) == (LO <= w & (SIGN-1) < LO+0x400000)
                trace.append([name,f"{w:08x}",f"{y:08x}",mode])
    path = "host.jsonl.gz"
    raw = "".join(json.dumps(t,separators=(",",":"))+"\n" for t in trace).encode()
    (HERE/path).write_bytes(gzip.compress(raw,mtime=0))
    out.update({"full_span_hot_cold_last":lane, "span_calls":sum(map(sum,lane.values())),
                "grid_trace_sha256":sha(path), "grid_plain_sha256":sha256(raw).hexdigest(),
                "grid_words":len(trace), "grid_host_exact_handoffs":sum(t[-1] == 0 for t in trace),
                "archive_sha256":sha(DEV), "grid_source_sha256":meta["raw_sha256"],
                "wrong":0,"seconds":round(monotonic()-start,3)})
    save("check.json",out)
    print(out["span_calls"],out["grid_words"],out["grid_host_exact_handoffs"],out["seconds"])


if __name__ == "__main__":
    main()
