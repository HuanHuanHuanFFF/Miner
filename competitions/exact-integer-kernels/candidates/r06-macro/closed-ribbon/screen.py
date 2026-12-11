"""Membership-free exact correction for a fully enumerated arithmetic query set."""

import ctypes as ct
import gzip
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile
from time import monotonic

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
ORIGINAL = HERE.parent / "exp-triangular/synth.py"
PRODUCER_SHA = "c9017dd46611713b9ee841ff51ed077d7013836bdf41e43f22462eb9d4df0a2a"
HEADER = ROOT / ".runtime/eik-r01/eik.h"
REFERENCE = ROOT / ".runtime/eik-r01/template.c"
STARTS = (0x3fb00000, 0xbfb00000)
LEN = 1 << 18
U32 = (1 << 32) - 1
M1, M2 = 0x9e3779b1, 0x85ebca6b


def sha(data):
    return sha256(data).hexdigest()


WRAPPER = r"""
uint32_t exp_triangle_pair(uint32_t, uint32_t *);
uint32_t eik_exp(uint32_t);

uint32_t census(uint32_t start, uint32_t stop)
{
    uint32_t n = 0, floor_word;
    for (uint32_t w = start; w < stop; ++w)
        n += (exp_triangle_pair(w, &floor_word) == 2u);
    return n;
}

/* This entry validates the two-candidate claim against exact-c, for every
 * word of a fixed natural shard. It does not use the official draw. */
uint32_t labels(uint32_t start, uint32_t stop,
                uint32_t *keys, uint8_t *values, uint32_t *count)
{
    uint32_t n = 0;
    for (uint32_t w = start; w < stop; ++w) {
        uint32_t floor_word;
        uint32_t kind = exp_triangle_pair(w, &floor_word);
        uint32_t true_word = eik_exp(w);
        if (kind == 1u) {
            if (true_word != floor_word)
                return w;
        } else {
            if (kind != 2u || true_word - floor_word > 1u)
                return w;
            keys[n] = w;
            values[n] = (uint8_t)(true_word - floor_word);
            ++n;
        }
    }
    *count = n;
    return 0;
}
"""


def instrument(p):
    spec = importlib.util.spec_from_file_location("prior_triangle", ORIGINAL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.generate(p)["source_sha256"] == PRODUCER_SHA
    src = p.read_text(encoding="ascii")
    edits = (
        ("exp_triangle_probe(uint32_t w)", "exp_triangle_pair(uint32_t w, uint32_t *first)"),
        ("""        if ((s & 255u) > 242u)
            return 0;
        return ((base | 0x7fffffu) + 1u) + (s >> 8);""",
         """        *first = ((base | 0x7fffffu) + 1u) + (s >> 8);
        return ((s & 255u) > 242u) ? 2u : 1u;"""),
        ("""    if ((r & 127u) > 114u)
        return 0;
    return base + (r >> 7);""",
         """    *first = base + (r >> 7);
    return ((r & 127u) > 114u) ? 2u : 1u;"""),
    )
    for a, b in edits:
        assert src.count(a) == 1
        src = src.replace(a, b)
    p.write_bytes((src + WRAPPER).encode("ascii"))
    return sha(p.read_bytes())


def xhash(x, c):
    x = ((x ^ (x >> 16)) * c) & U32
    return x ^ (x >> 16)


def columns(key, salt, slots):
    h = xhash(key ^ salt, M1)
    bits = 32 - (slots - 1).bit_length()
    i = ((h >> (32-bits)) * slots) >> bits
    m = xhash((h + key) & U32, M2) | 1
    return i, m


def solve(pairs, salt, slots):
    pivots = [0] * (slots + 32)
    rhs = bytearray(slots + 32)
    rank = 0
    for key, bit in pairs:
        i, m = columns(key, salt, slots)
        while m:
            skip = (m & -m).bit_length() - 1
            i, m = i + skip, m >> skip
            if not pivots[i]:
                pivots[i], rhs[i] = m, bit
                rank += 1
                break
            m, bit = m ^ pivots[i], bit ^ rhs[i]
        else:
            if bit:
                return None, rank

    window = 0
    answer = bytearray((slots + 63)//32*4)
    for i in range(len(pivots) - 1, -1, -1):
        window = (window << 1) & U32
        if pivots[i]:
            bit = rhs[i] ^ ((pivots[i] & window).bit_count() & 1)
            window |= bit
            answer[i >> 3] |= bit << (i & 7)
    words = list(struct.unpack("<" + "I"*(len(answer)//4), answer))
    for key, expect in pairs:
        i, m = columns(key, salt, slots)
        a, s = i >> 5, i & 31
        window = (words[a] >> s) | ((words[a+1] << (32-s)) & U32)
        assert ((window & m).bit_count() & 1) == expect
    return bytes(answer), rank


def lookup_c(data, salt, slots):
    words = list(struct.unpack("<" + "I"*(len(data)//4), data))
    bits = 32 - (slots - 1).bit_length()
    return "static const uint32_t ribbon_bits[] = {\n" + "".join(
        "    " + ",".join(f"0x{a:08x}u" for a in words[i:i+6]) + ",\n"
        for i in range(0, len(words), 6)
    ) + f"""}};

uint32_t closed_bit(uint32_t key)
{{
    uint32_t h = key ^ {salt}u;
    h = (h ^ (h >> 16)) * {M1}u;
    h ^= h >> 16;
    uint32_t i = ((h >> {32-bits}) * {slots}u) >> {bits};
    uint32_t m = h + key;
    m = (m ^ (m >> 16)) * {M2}u;
    m = (m ^ (m >> 16)) | 1u;
    uint32_t a = i >> 5, s = i & 31u;
    uint32_t window = (ribbon_bits[a] >> s) | ((ribbon_bits[a+1u] << 1) << (31u-s));
    uint32_t p = window & m;
    p ^= p >> 16;
    p ^= p >> 8;
    p ^= p >> 4;
    return (0x6996u >> (p & 15u)) & 1u;
}}
"""


def compile_c(p, name, sources):
    lib = p / (name + (".dll" if os.name == "nt" else ".so"))
    flags = ["-std=c11", "-O2", "-ffreestanding", "-fno-builtin",
             "-fsanitize=undefined", "-fsanitize-undefined-trap-on-error",
             "-static-libgcc", "-shared", "-include", str(HEADER)]
    subprocess.run([os.environ.get("CC", "gcc"), *flags, *map(str, sources), "-o", str(lib)],
                   cwd=p, check=True, timeout=75)
    return ct.CDLL(str(lib))


def close(lib):
    if os.name == "nt":
        from _ctypes import FreeLibrary
        FreeLibrary(lib._handle)


def run():
    assert sha(HEADER.read_bytes()) == "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
    assert sha(REFERENCE.read_bytes()) == "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"
    start = monotonic()
    pairs, shard_rows, domain_rows = [], [], []
    with tempfile.TemporaryDirectory(prefix="eik-r06-ribbon-", dir=ROOT / ".runtime") as d:
        p = Path(d)
        witness = p / "instrumented.c"
        probe_sha = instrument(witness)
        lib = compile_c(p, "oracle", [witness, REFERENCE])
        u32 = ct.c_uint32
        lib.census.argtypes = [u32, u32]
        lib.census.restype = u32
        lib.labels.argtypes = [u32, u32, ct.POINTER(u32), ct.POINTER(ct.c_uint8), ct.POINTER(u32)]
        lib.labels.restype = u32
        for sign in (0, 1 << 31):
            for e in (-1, 0, 1, 2):
                a = sign + ((127 + e) << 23)
                n = lib.census(a, a + (1 << 23))
                domain_rows.append({"negative": bool(sign), "e": e, "ambiguous": n, "words": 1 << 23})
        for a in STARTS:
            keys, bits, n = (u32 * LEN)(), (ct.c_uint8 * LEN)(), u32(0)
            failure = lib.labels(a, a+LEN, keys, bits, ct.byref(n))
            assert not failure, hex(failure)
            pairs.extend(zip(keys[:n.value], bits[:n.value], strict=True))
            shard_rows.append({"start": hex(a), "words": LEN, "ambiguous": n.value,
                               "upper_choices": sum(bits[:n.value])})
        close(lib)

        # Fix the load from the design, not by sampling success on the corpus.
        slots = (len(pairs)*135 + 99)//100
        salts = (0x37b17a57, 0x2c0f1d31, 0xb8e1049d, 0xa51c08d3,
                 0xc3d0f583, 0x438ad701, 0xc5a86bdb, 0x72629b51)
        for salt in salts:
            data, rank = solve(pairs, salt, slots)
            if data:
                break
        else:
            raise ValueError("no consistent 32-column allocation at predeclared load")
        source = lookup_c(data, salt, slots)
        src = p / "lookup.c"
        src.write_bytes(source.encode("ascii"))
        c = compile_c(p, "lookup", [src])
        c.closed_bit.argtypes, c.closed_bit.restype = [u32], u32
        for w, b in pairs:
            assert c.closed_bit(w) == b, hex(w)
        close(c)

    raw = gzip.compress(b"".join(struct.pack("<IB", *q) for q in pairs), mtime=0)
    (HERE / "pairs.bin.gz").write_bytes(raw)
    (HERE / "bits.bin").write_bytes(data)
    all_n = sum(r["ambiguous"] for r in domain_rows)
    return {
        "scope": "full-domain arithmetic hit counts; exact-c exhaustive only across two fixed shards, not a score",
        "producer_source_sha256": PRODUCER_SHA, "instrumented_source_sha256": probe_sha,
        "native_verified_bit_lookup_source_sha256": sha(source.encode("ascii")),
        "domain": domain_rows, "all_ambiguous": all_n,
        "all_domain_bytes_at_one_bit_per_ambiguous_word": (all_n+7)//8,
        "shards": shard_rows,
        "packed_pair_format": "little-endian uint32 key, uint8 answer; only queried words",
        "pairs_gzip_sha256": sha(raw), "packed_array_sha256": sha(data),
        "lookup": {"queries": len(pairs), "slots": slots, "rank": rank, "table_bytes": len(data),
                   "bits_per_query": 8*len(data)/len(pairs), "salt": salt},
        "seconds": round(monotonic()-start, 3),
    }


if __name__ == "__main__":
    result = run()
    (HERE / "receipt.json").write_bytes((json.dumps(result, indent=2) + "\n").encode("ascii"))
    print(json.dumps(result, indent=2))
