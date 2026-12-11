"""One frozen carry-to-XOR-address circuit, exact natural quartets, whole-pack screen."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter, strftime
from zipfile import ZipFile
import _ctypes
import ctypes as ct
import gzip
import json
import math
import os
import struct
import subprocess as sp


HERE = Path(__file__).resolve().parent
RT = HERE.parents[4] / ".runtime/eik-r01"
ZIP = HERE.parents[1] / "r05-resume/measurement/artifact-48755072668.zip"
ZIP_SHA = "23fca8599904704734047723a341e658d65b3854d9b1a923ad7e14457e43c1df"
SOURCE = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
REF = {
    "template.c": "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df",
    "eik.h": "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca",
}
ISA = ("rv32im", "thumbv6m")
FN = ("exp", "sigmoid", "tanh")
SIGN, MASK = 1 << 31, (1 << 32) - 1
LO, HI = 0x3d000000, 0x41800000                 # raw magnitude: [2^-5,16)
ROW, STEP, SHIFT, STRATA = 1 << 20, 1 << 18, 10, 128
MOD, BYTE, CAP = 1 << (32 - SHIFT), 256, 64
ROWS = (HI - LO) // ROW
TABLE = 2 * len(FN) * (8 * ROWS + BYTE)
BASE_BYTES = dict(zip(ISA, (18960, 20500), strict=True))
TEXT = dict(zip(ISA, (552, 336), strict=True))  # Scheduled code; see LEDGER.md.
FEE = dict(zip(ISA, ((23, 12, 6), (23, 15, 9)), strict=True))  # hit, row miss, outside
WG = (.55, .30, .05)


def digest(b):
    return sha256(b).hexdigest()


def hx(w):
    return f"{w:08x}"


def stamp():
    return strftime("%Y-%m-%dT%H:%M:%S%z")


def scope(w):
    return LO <= (w & (SIGN-1)) < HI


def row(w):
    return w & ~(ROW - 1)


def profile(rs):
    """One chart block has one orbit under XOR orientation and free affine drift."""
    rs = list(rs)
    return min(((rs[h ^ 1]-rs[h]) % BYTE, (rs[h ^ 2]-rs[h]) % BYTE,
                (rs[h]-rs[h ^ 1]-rs[h ^ 2]+rs[h ^ 3]) % MOD) for h in range(4))


def rect(rs):
    a, b, c, d = rs
    return ((a - b - c + d + MOD//2) % MOD) - MOD//2


def weights(f, w):
    ex, sign, m = (w >> 23) & 255, w >> 31, w & ((1 << 23) - 1)
    n = 64 if 96 <= ex <= 134 else 4
    t = 0.
    if 0 < ex < 255:
        j = m // ((1 << 23)//n)
        a = math.ldexp(1., ex-127) / math.sqrt(2.)

        def nm(s):
            return math.erfc(a/s*(1+j/n)) - math.erfc(a/s*(1+(j+1)/n))

        t = (.9 if sign else .1)*nm(3) if f == "exp" else .5*(.8*nm(3)+.2*nm(1))
    return t, (1/(78*n) if 96 <= ex <= 134 else 0.), 1/(512*n)


def old_development():
    assert digest(ZIP.read_bytes()) == ZIP_SHA
    with ZipFile(ZIP) as z:
        m = json.loads(z.read("r05-public-portfolio.json"))
        b = z.read("r05-public-portfolio.jsonl.gz")
    assert m["scope"] == ("custom diagnostic only; no score corpus, hard or seed; "
                          "optimistic score proxy hard 1, size 0")
    assert m["source_sha256"]["50"] == SOURCE and m["raw_sha256"] == digest(b)
    old = {(t, f): {} for t in ISA for f in FN}
    for line in gzip.decompress(b).splitlines():
        t, f, wh, yh, steps = json.loads(line)
        w = int(wh, 16)
        assert w not in old[t, f]
        old[t, f][w] = (steps["50"], int(yh, 16), weights(f, w))
    for (t, f), words in old.items():
        assert len(words) == 6728
        for i, v in enumerate(m["targets"][t]["lanes"][f]["per_source"]["50"]):
            assert abs(math.fsum(q[i]*c for c, _, q in words.values())-v) < 1e-10
            assert abs(math.fsum(q[i] for _, _, q in words.values())-1.) < 1e-12
    assert all(old[ISA[0], f].keys() == old[ISA[1], f].keys() for f in FN)
    return old, digest(b)


def native_scan(old):
    """Fixed midpoint strata on low 18 bits, plus each old developer word's quartet."""
    for name, h in REF.items():
        assert digest((RT/name).read_bytes()) == h
    compiler = os.environ.get("CC", "gcc")
    gcc = sp.check_output([compiler, "--version"], text=True).splitlines()[0]
    all_rows, dev_sig, examples = {}, {}, {}
    hs = sha256()
    total = ccomp = 0
    center_offsets = range(STEP//(2*STRATA), STEP, STEP//STRATA)
    with TemporaryDirectory(dir=HERE, prefix=".reference-") as td:
        td = Path(td)
        out = td/("reference.dll" if os.name == "nt" else "reference.so")
        sp.run([compiler, "-std=c11", "-O2", "-ffreestanding", "-fno-builtin",
                "-shared", "-fsanitize=undefined", "-fsanitize-undefined-trap-on-error",
                *([] if os.name == "nt" else ["-fPIC"]),
                "-include", str(RT/"eik.h"), str(RT/"template.c"), "-o", str(out)],
               cwd=td, env={**os.environ, **dict.fromkeys(("TMP","TEMP","TMPDIR"), str(td))},
               check=True)
        lib = ct.CDLL(str(out))
        try:
            for fi, f in enumerate(FN):
                oracle = getattr(lib, "eik_"+f)
                oracle.argtypes, oracle.restype = [ct.c_uint32], ct.c_uint32
                dev = defaultdict(lambda: defaultdict(list))
                for w in old[ISA[0], f]:
                    if scope(w):
                        dev[row(w)][w % STEP].append(w)
                for s in (0, SIGN):
                    for a in range(LO+s, HI+s, ROW):
                        profiles = {}
                        maxrect = 0
                        first_large = None
                        for x in sorted(set(center_offsets) | dev[a].keys()):
                            ws = tuple(a+x+j*STEP for j in range(4))
                            ys = tuple(map(oracle, ws))
                            total += 4
                            hs.update(struct.pack("<B5I", fi, ws[0], *ys))
                            p = profile(ys)
                            dr = rect(ys)
                            maxrect = max(maxrect, abs(dr))
                            profiles.setdefault(p, (ws[0], ys))
                            if abs(dr) > 510 and first_large is None:
                                first_large = (ws[0], ys)
                            for w in dev[a].get(x, ()):
                                assert ys[(w-a)//STEP] == old[ISA[0], f][w][1]
                                assert old[ISA[0], f][w][1] == old[ISA[1], f][w][1]
                                ccomp += 2
                                dev_sig[f,w] = p
                        status = ("byte_rectangle" if first_large else
                                  "palette_capacity" if len(profiles) > CAP else "not_vetoed")
                        all_rows[f,a] = {"number_of_quartets": len(set(center_offsets) | dev[a].keys()),
                                         "profiles": len(profiles), "max_centered_rectangle": maxrect,
                                         "decision": status}
                        key = f + ("-" if s else "+") + "/" + status
                        if key not in examples and status != "not_vetoed":
                            cert = [first_large] if first_large else list(profiles.values())[:CAP+1]
                            why = [abs(rect(y)) > 510 for _, y in cert]
                            assert (status == "byte_rectangle" and all(why)) or (
                                not any(why) and len({profile(y) for _, y in cert}) > CAP)
                            examples[key] = [{"input0": hx(u), "RNE": [hx(v) for v in y],
                                              "rectangle": rect(y), "profile": profile(y)}
                                             for u,y in cert]
        finally:
            (_ctypes.FreeLibrary if os.name == "nt" else _ctypes.dlclose)(lib._handle)
    assert total == 4*sum(d["number_of_quartets"] for d in all_rows.values())
    assert ccomp == 2*len(dev_sig)
    return all_rows, dev_sig, examples, hs.hexdigest(), total, ccomp, gcc


def positive_value(w):
    e = w >> 23
    assert 1 <= e <= 254
    return F((w & 0x7fffff) + (1 << 23))*F(2)**(e-150)


def directed_word(f, w, y):
    """Independent exact-rational midpoint proof for the retained finite examples."""
    x = positive_value(w & (SIGN-1))
    z = x*(2 if f == "tanh" else 1)
    assert 0 < z <= 32
    # Use a strict geometric remainder and check midpoint margins explicitly.
    p = t = F(1)
    n = 72
    for k in range(1, n+1):
        t *= z/k
        p += t
    q = p + (t*z/(n+1))/(1-z/(n+2))
    if f == "exp":
        l, h = (1/q, 1/p) if w & SIGN else (p, q)
    elif f == "sigmoid":
        l, h = ((1/(1+q), 1/(1+p)) if w & SIGN else (p/(1+p), q/(1+q)))
    else:
        l, h = (p-1)/(p+1), (q-1)/(q+1)
    assert (y & SIGN) == (w & SIGN if f == "tanh" else 0)
    u = y & (SIGN-1)
    a, b, c = map(positive_value, (u-1, u, u+1))
    assert (a+b)/2 < l <= h < (b+c)/2, (f, hx(w), hx(y))


def independent_replay(examples):
    n = 0
    for tag, cert in examples.items():
        f = tag.split("/")[0][:-1]
        keys = set()
        for q in cert:
            y = tuple(int(u, 16) for u in q["RNE"])
            w = int(q["input0"], 16)
            for i in range(4):
                directed_word(f,w+i*STEP,y[i])
                n += 1
            # Independent profile: factor out the q=0 origin on each reflected
            # vector, drop both independent multiples-of-256 axis drifts.
            a, b, c, d = map(lambda v: (v-y[0]) % MOD, y)
            assert a == 0
            z = (d-b-c) % MOD
            assert z == q["rectangle"] % MOD
            norm = min((b%BYTE, c%BYTE, z), ((-b)%BYTE, (c+z)%BYTE, (-z)%MOD),
                       ((b+z)%BYTE, (-c)%BYTE, (-z)%MOD),
                       ((-b-z)%BYTE, (-c-z)%BYTE, z))
            assert norm == q["profile"]
            keys.add(norm)
        assert len(keys) == len(cert)
    return n


def control():
    """One deterministic wraparound case with real XOR quartets and nonzero rectangle."""
    a, w, b, h = 0x13581357, 0xc04042ff, 0xfff04d03, 0x41000000
    assert row(w) == row(w+3*STEP)
    tab = [((j**3 + 17*j + 31) % BYTE) - 128 for j in range(BYTE)]
    ps, js, ys = [], [], []
    for k in range(4):
        u = w + k*STEP
        p = (a*u+b) & MASK
        c = p >> SHIFT
        j = (p ^ c ^ (u >> 18)) & 255
        ps.append(p)
        js.append(j)
        ys.append((h+c+tab[j]) & MASK)
    assert len({p % STEP for p in ps}) == 1
    assert js == [js[0] ^ k for k in range(4)] and len(set(js)) == 4
    assert max(ps) - min(ps) > (1 << 31) and rect(ys) != 0
    assert profile(ys) == profile(tab[js[0]&~3:(js[0]&~3)+4])
    return {"raw": hx(w), "indices": js, "rectangle": rect(ys), "profile": profile(ys)}


def budget(old, all_rows, dev_sig):
    def pick(words, t, f, group, fees):
        # Baseline is same-word #50; no alternative frontend is attached.
        # Gift arbitrary routing, two banks independent per target AND group,
        # and free choice whether to enable any otherwise eligible word.
        hit, row_miss, outside = fees
        savings = [defaultdict(float), defaultdict(float)]
        cover = [defaultdict(float), defaultdict(float)]
        full, entered = [], []
        for w, (c, _, ws) in words.items():
            k = ws[group]
            full.append(k*c)
            entered.append(k*(c+(row_miss if scope(w) else outside)))
            if scope(w) and all_rows[f,row(w)]["decision"] == "not_vetoed":
                h = dev_sig[f,w]
                savings[w>>31][h] += k*max(0, c+row_miss-hit)
                cover[w>>31][h] += k
        largest = lambda bins: math.fsum(sorted(bins.values(), reverse=True)[:CAP])
        return (math.fsum(full), math.fsum(entered)-sum(map(largest,savings)), sum(map(largest,cover)))

    terms = {}
    for (t, f), words in old.items():
        terms[t,f] = {name: [pick(words,t,f,g,fees) for g in range(3)]
                      for name, fees in [("free", (0,0,0)), ("hit_only", (FEE[t][0],0,0)),
                                         ("scheduled", FEE[t])]}

    sizes = {"zero": (0,0), "charged_code_table_no_fallback_bytes": tuple(TABLE+TEXT[t] for t in ISA),
             "complete_8KiB": (8192,8192)}
    res = {}
    for name, size in sizes.items():
        frac = math.prod((65536+x)/(65536+BASE_BYTES[t]) for t, x in zip(ISA,size,strict=True))**.25
        res[name] = {"linked_size_each_target": size, "size_factor": frac}
        for style in ("free","hit_only","scheduled"):
            res[name][style+"_proxy_ratio"] = frac * math.prod(
                (ch/base)**(wg/6) for da in terms.values()
                for (base,ch,_), wg in zip(da[style], WG, strict=True))
    return {"groups": ["Typical", "Wide", "Uniform"],
            "hit_row_failure_outside_instructions": FEE, "static_text_literal_bytes": TEXT,
            "linked_size_reference_50": BASE_BYTES, "scenarios": res,
            "by_target_function": {"/".join(p): a for p,a in terms.items()},
            "terms_per_group": ["baseline_mean", "optimistic_changed_mean", "upper_hit_mass"],
            "scope": "same-word #50 developer trace only; Hard and the tail factor held fixed; "
                     "on misses restore #50 cost plus transfer, not a measured exact fallback. "
                     "Per group/target choose arbitrary eligible words and 64 profiles per sign "
                     "independently; gift all unseen behavior and fast routing. Ratios are not S."}


def main():
    t0, start = perf_counter(), stamp()
    test = control()
    old, raw_sha = old_development()
    rows, dev, examples, sha, n, pair_checks, gcc = native_scan(old)
    indep = independent_replay(examples)
    bn = budget(old,rows,dev)
    per_bank = {f+sign: Counter(r["decision"] for (g,a),r in rows.items()
                               if g==f and bool(a&SIGN)==(sign=="-"))
                for f in FN for sign in ("+","-")}
    receipt = {
        "start": start, "end": stamp(), "seconds": perf_counter()-t0, "gcc": gcc,
        "script_sha256": digest(Path(__file__).read_bytes()),
        "raw_domains": [[hx(LO+s),hx(HI+s)] for s in (0,SIGN)],
        "layout": {"row_words": ROW, "rows_per_bank": ROWS, "banks": 6,
                   "quarter_words": STEP, "fixed_natural_midpoints_per_row": STRATA,
                   "shift": SHIFT, "chart_slots_per_bank": BYTE, "profiles_per_bank": CAP,
                   "table_bytes": TABLE},
        "natural_reference": {"source_hashes": REF, "exact_c_words": n,
                              "packed_stream_sha256": sha, "packed_stream_format": "<B5I (function, raw0, y0,y1,y2,y3)",
                              "fixed_kit": "5a32428ad4aa23bce737d50a738ace24ddeeed2e",
                              "independent_rational_RNE_words": indep},
        "dev_provenance": {"zip_sha256": ZIP_SHA, "trace_sha256": raw_sha,
                           "reference_50_sha256": SOURCE, "independent_pairs_two_ISAs": pair_checks},
        "synthetic_wrap_control":test,
        "per_bank_row_veto": per_bank,
        "witnesses": examples,
        "rows": {f+"/"+hx(a): r for (f,a), r in rows.items()},
        "economics": bn,
    }
    (HERE/"result.json").write_bytes((json.dumps(receipt,indent=2)+"\n").encode("ascii"))
    print(n, indep, json.dumps(per_bank), json.dumps(bn["scenarios"],indent=2))


if __name__ == "__main__":
    main()
