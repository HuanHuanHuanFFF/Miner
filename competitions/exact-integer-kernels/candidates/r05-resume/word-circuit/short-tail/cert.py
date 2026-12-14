"""All true Thumb t_tw_low2 inputs: rational midpoint certificate, no score set."""

from fractions import Fraction as F
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from research import H, exp_bounds, rne, val, read_ref

S = 1 << 31
STARTS = tuple(E*H for E in range(120, 124))


def digest(b):
    return sha256(b).hexdigest()


def source():
    text = read_ref("#50").read_bytes().decode("ascii").replace("\r\n", "\n")
    assert text.count("return t_tw_low2(") == 2
    assert text.count("    goto t_ev7;") >= 1   # check within tanh below
    f = text.split("static uint32_t t_eik_tanh(uint32_t t_w)\n")[1].split("struct t_cbank")[0]
    for s in (
        "new_var11 = 1;",
        "if (((int32_t) t_t) < 0)",
        "if (new_var18 < 124)",
        "if (new_var18 >= (119 + new_var11))",
        "t_bq = &t_bk1;",
        "if (((int32_t) (t_f - t_r[3])) < 0)",
        "if ((t_w * t_w) == 5u)",
        "goto t_ev11;\n\n  return t_tw_low2(t_t, t_r);",
    ):
        assert f.count(s) == 1, s
    assert f.count("goto t_ev7;") == 1
    assert f.count("goto t_ev11;") == 1
    assert {x*x % 8 for x in range(8)} == {0, 1, 4}
    meta = "static const struct t_bm t_bk1={0xFFFFFu,(const uint8_t *)t_srow,0x41F0u};"
    assert text.count(meta) == 1
    return text


def rows(text):
    src = text.split("static const struct t_ep t_srow[56]={\n", 1)[1].split("};", 1)[0]
    all_rows = [tuple(int(c.removesuffix("u"), 0) for c in line.strip("{},").split(","))
                for line in src.splitlines()]
    assert len(all_rows) == 56 and all(len(row) == 4 for row in all_rows)
    out = []
    for start in STARTS:
        for j in range(8):
            a = start + (j << 20)
            off = ((a >> 16) & 0x41f0)
            assert off % 16 == 0 and ((a | S) >> 16 & 0x41f0) == off
            row = all_rows[off//16]
            assert (row[3] != 0) == (j == 0)
            if j == 0:
                assert row[3] < (1 << 14)
                out.append(row)
    return out


def model(w, row):
    q, v, p, _ = row
    f = w & 0x3fff
    a = (q >> 16)*(f >> 4)
    i = v + (a >> 12)
    b = (i >> 6)*f
    z = p + (b >> 10)
    m = (w & (H-1)) + H
    y = (m << 8) + 200 - (z >> 6)
    assert all(0 <= n < 2**32 for n in (a, i, b, z, (m << 8)+200, y))
    return y


def bound(w, e):
    x = val(w)
    for degree in (10, 14, 20):
        a, b = exp_bounds(2*x, degree)
        lo, hi = (a-1)/(a+1), (b-1)/(b+1)
        y, yh = rne(lo), rne(hi)
        if y == yh:
            coordinate = F(2)**(24-e)
            return y, lo*coordinate, hi*coordinate
    raise AssertionError(hex(w))


def rate(w, n, sigma):
    # Every word has its preimage under round-to-nearest for continuous x.
    l = float((val(w-1)+val(w))/2)
    h = float((val(w+n-1)+val(w+n))/2)
    return math.erf(h/(math.sqrt(2)*sigma)) - math.erf(l/(math.sqrt(2)*sigma))


def main():
    records, segment, false_words = [], [], []
    for i, (start, row) in enumerate(zip(STARTS, rows(source()))):
        e, n = i-7, row[3]
        rr, naive, p16, all_biases = [], 0, 0, [-127, 127]
        for w in range(start, start+n):
            t = model(w, row)
            want, lo, hi = bound(w, e)
            assert H < lo <= hi < 2*H and start-H <= want <= start
            eps_l, eps_h = t-64-128*hi, t-64-128*lo
            rho = t & 127
            truth = want-start+2*H
            wrong = t>>7 != truth
            naive += wrong
            p16 += wrong and rho >= 16
            if wrong and len(false_words) < 8:
                false_words.append(dict(word=f"{w:08x}", old_phase=rho, estimate=t>>7, truth=truth))
            all_biases[0] = max(all_biases[0], 128*truth-t)
            all_biases[1] = min(all_biases[1], 128*(truth+1)-1-t)
            rr.append((w, t, truth, eps_l, eps_h))
        lo_i = math.floor(min(a for _, _, _, a, _ in rr))
        hi_i = math.ceil(max(b for _, _, _, _, b in rr))
        segment.append({
            "e": e, "lo_word": f"{start:08x}", "length_per_sign": n, "row": row,
            "eps_integer_enclosure": [lo_i, hi_i],
            "eps_interval_extrema_approx": [float(min(a for _, _, _, a, _ in rr)),
                                            float(max(b for _, _, _, _, b in rr))],
            "estimate_wrong_per_sign": naive, "wrong_even_when_phase_ge_16_per_sign": p16,
            "constant_bias_feasible_interval": all_biases,
            "typical_mass_either_sign_norm_1": rate(start, n, 1),
            "typical_mass_either_sign_norm_3": rate(start, n, 3),
        })
        records.extend(rr)

    emin = min(s["eps_integer_enclosure"][0] for s in segment)
    emax = max(s["eps_integer_enclosure"][1] for s in segment)
    # Correction g = t_y - emin yields one-sided phase error. Strict
    # enclosures below make phase == hi-lo safe too, with no tie assumption.
    def accepted(t, lo, hi):
        assert lo <= hi
        g = t-lo
        return g & 127 >= hi-lo

    keep_same = 0
    for row, (start, v) in zip(segment, zip(STARTS, rows(source()))):
        rr = [rec for rec in records if start <= rec[0] < start+v[3]]
        cnt = 0
        for w, t, truth, a, b in rr:
            assert emin < a <= b < emax
            yes = accepted(t, emin, emax)
            if yes:
                assert ((t-emin) >> 7) == truth
            cnt += yes
            keep_same += yes and (t>>7 == (t-emin)>>7)
        row["accepted_per_sign"] = cnt
        row["unresolved_per_sign"] = len(rr)-cnt
    n = len(records)
    gain = sum(r["accepted_per_sign"] for r in segment)
    out = {
        "seed": None, "parent_sha256": digest(read_ref("#50").read_bytes()),
        "only_live_call": "t_eik_tanh -> t_lmid2 -> t_ev11 -> t_ev7 -> t_tw_low2(w, row)",
        "discarded_static_call": "return after unconditional goto t_ev11; no label",
        "alternate_t_ev7": "dominated by w*w == 5 modulo 2^32, impossible modulo 8",
        "numerical_proof": "rational positive Taylor+geometric tail of exp(2x) "
                           "then (E-1)/(E+1); enumerate full live domain; last below upper binade",
        "coordinate": "eps = y - 64 - 128*tanh(abs(x))*2**(24-e)",
        "global_eps_enclosure": [emin, emax],
        "safe_g": "g = t_y - eps_min; (g & 127) >= eps_max - eps_min; return rank(g>>7)",
        "known_call_words_both_signs": 2*n,
        "accepted_both_signs": 2*gain,
        "unresolved_both_signs": 2*(n-gain),
        "new_rank_equals_old_guess_on_accepted_both_signs": 2*keep_same,
        "global_constant_bias_interval_fit": [max(r[2]*128-r[1] for r in records),
                                               min((r[2]+1)*128-1-r[1] for r in records)],
        "mass": {
            "uniform": 2*n/2**32, "wide_uniform_exp_and_mantissa": n/(H*40),
            "typical_norm_1": sum(r["typical_mass_either_sign_norm_1"] for r in segment),
            "typical_norm_3": sum(r["typical_mass_either_sign_norm_3"] for r in segment),
        },
        "wrong_samples": false_words, "by_exponent": segment,
    }
    (HERE/"cert-receipt.json").write_text(json.dumps(out, indent=2)+"\n", encoding="ascii", newline="\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
