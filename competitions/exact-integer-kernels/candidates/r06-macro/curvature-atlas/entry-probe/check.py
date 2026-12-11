"""Fixed unscored development grids, independent fixed exact-c, UB traps."""

from contextlib import contextmanager
import ctypes as ct
import gzip
import json
import os
import struct
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic
from zipfile import ZipFile

from synth import HERE, M, REF_HASH, atlas, digest, fixed_files, generate, model

R05 = HERE.parents[2] / "r05-resume"
ARC = R05 / "measurement/artifact-48762547013.zip"
ARC_HASH = "afbbc984892b216edc5cbed46bb5ecb50228f97b14aeea25028e30b74a7dc461"
BASE_HASH = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
CC = os.environ.get("CC", "gcc")
FLAGS = [
    "-std=c11", "-O2", "-ffreestanding", "-fno-builtin", "-ftrivial-auto-var-init=zero",
    "-fsanitize=undefined", "-fsanitize-undefined-trap-on-error", "-ftrapv",
]
BOUNDARY = [
    0x00000000, 0x80000000, 0x7f800000, 0xff800000, 0x7f800001, 0xffc12345,
    0x42b17217, 0x42b17218, 0xc2aeac50, 0xc2aeac51, 0xc2cff1b4, 0xc2cff1b5,
]


def controls():
    assert digest(ARC.read_bytes()) == ARC_HASH
    with ZipFile(ARC) as z:
        raw = z.read("r05-exp-hot-trace.jsonl.gz")
        receipt = json.loads(z.read("r05-exp-hot-trace.json"))
        assert digest(raw) == receipt["raw_sha256"]
        assert digest(z.read("former-50.c")) == receipt["source_sha256"]["base"] == BASE_HASH
        # Read only the explicit archival development diagnostic, not compare.json.
        packed = {}
        for line in gzip.decompress(raw).splitlines():
            name, label, sign, e, group, w, y, n, *_ = json.loads(line)
            if label != "base":
                continue
            w, y = int(w, 16), int(y, 16)
            assert sign == w >> 31 and e == ((w >> 23) & 255) - 127
            tab = packed.setdefault(name, {})
            assert w not in tab
            tab[w] = (y, n, group)
        assert list(packed) == ["rv32im", "thumbv6m"]
        assert packed["rv32im"].keys() == packed["thumbv6m"].keys()
        assert len(packed["rv32im"]) == 1088
        return packed, digest(raw)


def exact_grid(a, stride, baseline):
    p = set(BOUNDARY) | set(a[3]) | set(baseline)
    for s in (0, 1 << 31):
        for e in range(-3, 3):
            w0 = s | ((e + 127) << 23)
            p.update((w0 - 1, w0, w0 + 1, w0 + M - 1, w0 + M, w0 + M + 1))
            p.update(range(w0, w0 + M, stride))
    return sorted(p)


def grid_hash(words):
    return digest(struct.pack(f"<{len(words)}I", *words))


HOST_C = """
uint32_t atlas_probe(uint32_t);
uint32_t atlas_entry(uint32_t);

uint32_t verify(uint32_t count, const uint32_t *words, uint32_t stats[3])
{
    for (uint32_t i = 0; i < count; ++i) {
        uint32_t x = words[i];
        uint32_t got = atlas_probe(x);
        uint32_t exact = eik_exp(x);
        if (got) {
            ++stats[0];
            if (got != exact) return i + 1u;
        } else {
            ++stats[1];
        }
        if (atlas_entry(x) != exact) {
            ++stats[2];
            return i + 1u;
        }
    }
    return 0u;
}
"""


@contextmanager
def build_host(source):
    h, ref = fixed_files()
    with TemporaryDirectory(prefix="host-build-", dir=HERE) as d:
        from pathlib import Path
        path = Path(d)
        c, harness = path / "atlas.c", path / "check.c"
        c.write_bytes(source)
        harness.write_bytes(HOST_C.encode("ascii"))
        libpath = path / ("check.dll" if os.name == "nt" else "check.so")
        env = dict(os.environ, TMP=d, TEMP=d, TMPDIR=d)
        subprocess.run([CC, *FLAGS, "-shared", "-static-libgcc", "-include", str(h),
                        str(c), str(harness), str(ref), "-o", str(libpath)],
                       cwd=path, env=env, check=True, timeout=45)
        lib = ct.CDLL(str(libpath))
        for name in ("atlas_probe", "atlas_entry", "eik_exp"):
            f = getattr(lib, name)
            f.argtypes = [ct.c_uint32]
            f.restype = ct.c_uint32
        lib.verify.argtypes = [ct.c_uint32, ct.POINTER(ct.c_uint32), ct.POINTER(ct.c_uint32)]
        lib.verify.restype = ct.c_uint32
        try:
            yield lib
        finally:
            if os.name == "nt":
                from _ctypes import FreeLibrary
                FreeLibrary(lib._handle)


def write_json(path, result):
    path.write_bytes((json.dumps(result, indent=2) + "\n").encode("ascii"))


def main():
    start = monotonic()
    a = atlas()
    source, srcinfo = generate(a)
    trace, _ = controls()
    words = exact_grid(a, 257, trace["rv32im"])
    stats = (ct.c_uint32 * 3)()
    buf = (ct.c_uint32 * len(words))(*words)
    with build_host(source) as lib:
        bad = lib.verify(len(words), buf, stats)
        assert not bad, hex(words[bad - 1])
        target_grid = exact_grid(a, 8179, trace["rv32im"])
        # Full product in Python and the portable C path must yield identical decisions.
        for w in target_grid:
            assert lib.atlas_probe(w) == model(w, a)[0], hex(w)
    result = {
        "scope": "fixed development grid; actual portable C11 path with fallback to separately compiled fixed exact-c",
        "source_sha256": srcinfo["generated_source_sha256"],
        "host_check_c_sha256": digest(HOST_C.encode("ascii")),
        "reference_sha256": REF_HASH,
        "gcc": subprocess.check_output([CC, "--version"], text=True).splitlines()[0],
        "flags": FLAGS,
        "grid": "stride 257 in each sign/input binade, all tile edges (±1 word), domain & special edges, archived development words",
        "grid_u32le_sha256": grid_hash(words),
        "n": len(words),
        "exact_accepted": stats[0],
        "exact_fallback_returns": stats[1],
        "mismatch": stats[2],
        "c_model_common_grid_n": len(target_grid),
        "c_model_common_grid_u32le_sha256": grid_hash(target_grid),
        "seconds": round(monotonic() - start, 3),
    }
    write_json(HERE / "host.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
