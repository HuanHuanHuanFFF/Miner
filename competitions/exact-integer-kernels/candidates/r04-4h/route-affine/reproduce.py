"""One deterministic central-domain batch; no score-set seed or packages needed."""
import collections
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

here = Path(__file__).resolve().parent
root = here.parents[4]
runtime = root / ".runtime"
previous = here.parents[1] / "r03-90m"
parent = previous / "analysis" / "public-champion-50.c"
cases = {
    "sigmoid+": ("sigmoid-core.bin", 0, 0x3F000000, "8011b49abcc74ed8382ac78eecece2ad20a7dca739279969d2899eb591fe7f68"),
    "sigmoid-": ("sigmoid-negative-core.bin", 3, 0xBF000000, "3afd8b2989e951952366d8e64883d408684b832d66f55c7f436a2b05600541f4"),
    "tanh±": ("tanh-core.bin", 1, 0x3F000000, "8df9d490bf03500c35e3b6fa9e60f2ed3df295b5caaf76c8af7763f76476d344"),
}


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def run(*args):
    return subprocess.check_output([str(a) for a in args], text=True)


def f32(word):
    return struct.unpack("<f", struct.pack("<I", word))[0]


def mass(word, end, signs):
    """Population probability after RNE to binary32, not a finite-seed estimate."""
    u, v = word & 0x7fffffff, end & 0x7fffffff
    a = (f32(u-1) + f32(u)) / 2
    b = (f32(v-1) + f32(v)) / 2
    return signs * sum(p * (math.erfc(a / (math.sqrt(2)*s)) -
                            math.erfc(b / (math.sqrt(2)*s))) / 2
                       for p, s in ((.8, 3), (.2, 1)))


def main():
    assert sha(parent) == "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
    with tempfile.TemporaryDirectory(dir=here) as tmp:
        tmp = Path(tmp)
        machine = tmp / "scan.exe"
        dump = tmp / "dump.exe"
        run("gcc", "-O2", "-std=c11", "-Wall", "-Wextra", "-Werror", here/"scan.c", "-o", machine)
        for name, (file, fn, lo, expected) in cases.items():
            data = runtime / "eik-r03-inverse" / file
            if not data.exists():
                if not dump.exists():
                    run("gcc", "-O2", "-std=c11", "-include", runtime/"eik-r01/eik.h",
                        "-DEIK_SEL=0", parent, previous/"inverse/dump_words.c", "-o", dump)
                data = tmp / file
                run(dump, fn, hex(lo), hex(lo+(1 << 24)), data)
            assert data.stat().st_size == 4 * (1 << 24) and sha(data) == expected, data
            for k in (14, 16):
                output = run(machine, k, f"{lo:08x}", data)
                results = list(csv.DictReader(io.StringIO(output)))
                assert len(results) == 1 << (24-k)
                ranks, deps = collections.Counter(), collections.Counter()
                k_mass = collections.defaultdict(list)
                rank_witness = None
                affine = projection = 0
                for i, row in enumerate(results):
                    word = int(row["word"], 16)
                    assert word == lo + (i << k) and int(row["k"]) == k
                    rank = int(row["lsb_hash_rank"])
                    d = int(row["lsb_dependencies"], 16).bit_count()
                    assert 0 <= rank <= d <= k
                    affine += int(row["word_affine"])
                    projection += int(row["word_projection"])
                    ranks[rank] += 1
                    deps[d] += 1
                    k_mass[d].append(mass(word, word+(1 << k), 2 if name == "tanh±" else 1))
                    if rank_witness is None and int(row["lsb_ones"]) % 2:
                        rank_witness = {"input_word": row["word"], "k": k, "lsb_ones": int(row["lsb_ones"])}
                print(json.dumps(dict(
                    case=name, k=k, unique_magnitude_words=1 << 24, cells=len(results),
                    lsb_minimum_gf2_hash_rank_counts=ranks, lsb_relevant_bit_counts=deps,
                    typical_mass_by_relevant_bits={d: math.fsum(p) for d, p in k_mass.items()},
                    whole_word_affine_cells=affine, whole_word_projection_cells=projection,
                    first_odd_weight_witness=rank_witness, oracle_words_sha256=expected,
                    scan_csv_sha256=hashlib.sha256(output.encode()).hexdigest()), ensure_ascii=True))


def audit_witnesses():
    official = runtime / "eik-r01"
    assert sha(official/"template.c") == "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"
    assert sha(official/"eik.h") == "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
    with tempfile.TemporaryDirectory(dir=here) as path:
        tmp = Path(path)
        dump = tmp / "exact.exe"
        run("gcc", "-O2", "-std=c11", "-include", official/"eik.h", official/"template.c",
            previous/"inverse/dump_words.c", "-o", dump)
        for name, word, ones in (("sigmoid+", 0x3F008000, 8191),
                                 ("sigmoid-", 0xBF008000, 8191),
                                 ("tanh±", 0x3F000000, 8189)):
            _, fn, _, _ = cases[name]
            data = tmp / "witness.bin"
            run(dump, fn, hex(word), hex(word + (1 << 14)), data)
            raw = data.read_bytes()
            assert len(raw) == 4 * (1 << 14) and sum(b & 1 for b in raw[::4]) == ones
            print(json.dumps(dict(case=name, input_word=f"{word:08x}", k=14, lsb_ones=ones,
                                  official_template_output_sha256=sha(data)), ensure_ascii=True))


if __name__ == "__main__":
    if sys.argv[1:] == ["--witnesses"]:
        audit_witnesses()
    elif not sys.argv[1:]:
        main()
    else:
        raise SystemExit("usage: reproduce.py [--witnesses]")
