"""Reproducible engineering screen. Reads only the public development trace."""
from collections import Counter, defaultdict
from fractions import Fraction as F
import gzip
import json
import math
import platform
import subprocess
import time

from model import (HERE, HI, LO, INF, U, P, SIGN, NAMES, REF, enclosure, make_bank,
                   oracle, project, raw48, resolve, sha, witnesses)
from target import helpers, ir

ISA = ("rv32im", "thumbv6m")
HIST = (HERE.parents[1]/"r05-resume/measurement/run-48755072668/"
        "eik-r03-90m-48755072668/r05-public-portfolio.jsonl.gz")
SIZES = (18960, 20500)
ARCHIVE = "fb1f8c067fe333b8491d405648b77730a0cd67fd5aaa52cfb9fd280520654b3d"
WEIGHTS = {"typical": .55, "wide": .30, "uniform": .05}


def hx(w):
    return f"{w:08x}"


def density(f, w):
    # Same stratum quadrature as ../central-budget; not uniform sample means.
    e = w >> 23 & 255
    n = 64 if 96 <= e <= 134 else 4
    j = (w & 0x7fffff) // ((1 << 23)//n)
    a, b = [math.ldexp(1+i/n, e-127) for i in (j, j+1)]

    def half(sd):
        k = sd*math.sqrt(2)
        return math.erfc(a/k) - math.erfc(b/k)

    typ = ((.9 if w & SIGN else .1)*half(3) if not f else .4*half(3)+.1*half(1))
    return {"typical": typ if 0 < e < 255 else 0.,
            "wide": 1/(78*n) if n == 64 else 0., "uniform": 1/(512*n)}


def edges():
    # Domain guards, both sides of integer blocks, extrema, natural midpoint family.
    for f in range(3):
        for s in (0, SIGN):
            for j in (0, 1, 0x7fffff, INF, INF+1, SIGN-1):
                yield (f, s | j)
            for a in (LO[f], HI[f], 117 << 23, 121 << 23):
                for d in (-1, 0, 1):
                    yield f, s | (a+d)
            for i in range(1, 128):
                e = i.bit_length()-1
                w = ((127+e-(f == 2)) << 23) + ((i-(1 << e)) << (23-e))
                for d in (-1, 0, 1):
                    yield f, s | (w+d)
    for w, *_ in witnesses():
        for d in (-1, 0, 1):
            yield 1, w+d


def validate(f, w, result, exact):
    stage, y, a, b = result
    if stage != "direct":
        l, r = enclosure(F(raw48(f, w), 1 << 48))
        e, q = divmod(a, U)
        assert q-4 < l*(U << e) <= r*(U << e) < q+11
        assert b-4 < l*(P << e) <= r*(P << e) < b+27
        for t in (l, r):
            assert project(f, w, t.numerator, t.denominator) == exact
    if f == 2 and LO[2] <= (w & (SIGN-1)) < (121 << 23):
        assert stage in ("lift", "unresolved")
    assert y is None or y == exact, (f, hx(w), y, exact)


def main():
    start = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    bank = make_bank()
    assert sha(HIST) == ARCHIVE
    hist = defaultdict(dict)
    with gzip.open(HIST, "rt", encoding="ascii") as file:
        for arch, fn, w, y, counts in map(json.loads, file):
            key = (NAMES.index(fn), int(w, 16))
            assert key not in hist[arch]
            hist[arch][key] = (int(y, 16), counts["50"])
    dev = set(hist[ISA[0]])
    assert dev == set(hist[ISA[1]]) and all(sum(i == f for i, w in dev) == 6728 for f in range(3))
    extra = set(edges()) - dev
    cases = sorted(dev | extra)
    records, refused, stat = {}, [], defaultdict(Counter)
    with oracle() as ref:
        for f, w in cases:
            result = resolve(f, w, bank)
            exact = ref[f](w)
            validate(f, w, result, exact)
            st, y, a, b = result
            if st == "unresolved":
                refused.append([NAMES[f], hx(w), hx(exact)])
                y = ref[f](w)  # real fallback in this host experiment
            assert y == exact
            records[f, w] = [st, hx(y), f"{a:016x}", f"{b:016x}"]
            stat["dev" if (f, w) in dev else "extra"][NAMES[f]+"_"+st] += 1
    proof = []
    for w, h, n, s in witnesses():
        st, y, *_ = records[1, w]
        assert st == "unresolved"
        proof.append({"w": hx(w), "z": f"{n}*2^-{s}", "q60_ceil": h, "exact": y,
                      "cell_outputs": [hx(project(1, w, t, P)) for t in (h-1, h)]})
    t, isa = helpers()
    board = {}
    log_ratio = 0.
    shape = 1.
    for arch, old_bytes in zip(ISA, SIZES, strict=True):
        text = ir(arch, bank)
        obj, asm = t.target_obj(isa, text, arch)
        pc, maps, sizes, rel = isa.image(obj, "probe")
        for ext, payload in ((".s", asm.encode("ascii")), (".elf", obj)):
            (HERE/("probe-"+arch+ext)).write_bytes(payload)
        emu = getattr(isa, t.ARCH[arch][-1])
        assert sizes[".rodata"] == 3712
        shape *= ((65536+sum(sizes.values()))/(65536+old_bytes))**.25
        stats = defaultdict(Counter)
        totals = defaultdict(Counter)
        dual = {}
        for f, w in cases:
            st, y, a, b = records[f, w][:4]
            need = st in ("lift", "unresolved")
            v, n = emu(pc, maps, (w, f, int(need)))
            assert v == int(b if need else a, 16), (arch, f, hx(w), st, hex(v))
            tag = st if st != "direct" else ("tiny" if (w & (SIGN-1)) < LO[f] else "large")
            stats[tag][n] += 1
            baseline = None
            if (f, w) in dev:
                expected, baseline = hist[arch][f, w]
                assert y == hx(expected)
                for g, p in density(f, w).items():
                    c = totals[NAMES[f]+"_"+g]
                    c["probability"] += p
                    c["base"] += p*baseline
                    c["prefix"] += p*n
                    c["entered_high"] += p*need
                    c["unresolved"] += p*(st == "unresolved")
                    c["high_cost_part"] += p*n*need
            records[f, w].extend((n, baseline))
            if need:
                # Counterfactual low-only return on the very same raw word.
                l, m = emu(pc, maps, (w, f, 0))
                assert l == int(a, 16)
                dual.setdefault("delta", Counter())[n-m] += 1
                records[f, w].append(m)
            else:
                records[f, w].append(None)
        for name in NAMES:
            for g, weight in WEIGHTS.items():
                c = totals[name+"_"+g]
                assert abs(c["probability"]-1.) < 1e-10
                log_ratio += weight*math.log(c["prefix"]/c["base"])/6.
        board[arch] = {"sections": sizes, "relocations": rel,
                       "ir_sha256": t.sha(text.encode("ascii")),
                       "counts_all": {k: t.slim_hist(v) for k, v in stats.items()},
                       "refine_minus_low_counterfactual": t.slim_hist(dual["delta"]),
                       "dev_only": totals}
    raw = b"".join((json.dumps([NAMES[f], hx(w), (f,w) in dev]+a,
                               separators=(",", ":"))+"\n").encode("ascii")
                   for (f, w), a in records.items())
    (HERE/"trace.jsonl.gz").write_bytes(gzip.compress(raw, mtime=0))
    result = {
        "scope": "optimistic prefix only; projected RNE / high exponent / fallback / other wrappers not charged",
        "input": {"dev_sha256": ARCHIVE, "dev": len(dev), "extra": len(extra),
                  "pins": REF, "fixed_base_bytes": SIZES},
        "trace_columns": "fn word dev stage exact_result low_pack lift_B rv_n rv_dev50 rv_cf_low thumb_n thumb_dev50 thumb_cf_low",
        "routes": stat, "unresolved_host_exact_c": refused, "q60_witnesses": proof,
        "mismatches": 0, "board": board,
        "conditional": {"notes": "T/W/U paired #50 development only, difficult and tail terms held at ratio 1",
                        "prefix_only_size_factor": shape, "dev_only_cost_ratio": math.exp(log_ratio),
                        "combined": shape*math.exp(log_ratio)},
        "toolchain": {"host": platform.platform(), "python": platform.python_version(),
                      "gcc": subprocess.check_output(["gcc", "--version"], text=True).splitlines()[0],
                      "llvm": isa.llvm.llvm_version_info,
                      "helper_sha256": sha(HERE.parent/"shared-forward/forward.py"),
                      "load_sha256": sha(HERE.parent/"modular-rank-lift/common.py"),
                      "decoder_sha256": sha(t.TRACE), "targets": t.ARCH},
        "run": [start, time.strftime("%Y-%m-%dT%H:%M:%S%z")],
        "files": {p.name: sha(p) for p in sorted(HERE.iterdir())
                  if p.suffix in (".py", ".gz", ".elf", ".s")},
    }
    (HERE/"result.json").write_bytes((json.dumps(result, indent=2)+"\n").encode("ascii"))
    print(stat, len(proof), result["conditional"])
    for arch in ISA:
        print(arch, board[arch]["sections"])
        print({k: (v["n"], v["min"], v["max"]) for k, v in board[arch]["counts_all"].items()})
        print({k: round(v["entered_high"]*100, 4) for k, v in board[arch]["dev_only"].items()})


if __name__ == "__main__":
    main()
