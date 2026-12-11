"""Finite index/old-address checks for the pinned sources, not a full C verifier.

The source control-flow intervals and ABI assumptions used below are in README.md.
Every reduction here is on a lookup index (frequently fewer bits than a word).
"""

import re

from build import INPUTS, generate, json_write, pinned_inputs, sha

MASK = 0xffffffff
FRAC = 0x7fffff


def u32(n):
    return n & MASK


def s32(n):
    return (u32(n) ^ 0x80000000) - 0x80000000


def ror9(n):
    return (n >> 9) | u32(n << 23)


def nums(s):
    return [int(x.rstrip("uU"), 0) for x in re.findall(r"-?(?:0x[0-9a-fA-F]+|\d+)[uU]?", s)]


def body(s, name):
    m = re.search(rf"^static const [^\n]*\b{name}(?:\[[^\n]*\])?\s*=\s*\{{([^;]*)\}};",
                  s, re.M | re.S)
    assert m is not None, name
    return m[1]


def rows(s, name):
    return [nums(x) for x in re.findall(r"\{([^{}]+)\}", body(s, name))]


def table(s, name):
    return nums(body(s, name))


def limits(items, length, last=0):
    low, high = min(items), max(items)
    assert 0 <= low <= high and high + last < length, (low, high, last, length)
    return {"first": low, "last": high, "furthest_deref": high + last, "table_length": length}


def endpoints(lo, hi, f, length, last=0):
    return limits((f(lo), f(hi)), length, last)


def ta_index(t, bias):
    return ((((t >> 14) + 16) & ~31) >> 4) + 1 - bias


def rx_cell(row, w):
    c0, c1, c2, c3, _ = row
    t = s32(w << 14)
    m = lambda x: (x * t) >> 32
    return u32(c0 + m(c1 + m(c2 + m(c3))))


def rv(s):
    ta = rows(s, "ta_r")
    tl = rows(s, "tl_r")
    tld = rows(s, "tld_r")
    kr = rows(s, "kr_r")
    ext = table(s, "ext_r")
    ex8 = table(s, "ex8_r")
    assert len(ex8) == 256 + 256 + 15
    assert all(x >= 1 << 31 for x in ex8[:256])
    assert len(ta) == 138
    deep_lo, deep_hi = 0xc0fff001, 0xc2cfffff
    deep_bins = []
    for e in range(deep_lo >> 23, (deep_hi >> 23) + 1):
        sn = e - 375
        i = 2 * sn - 15
        assert 0 <= i < i + 1 < 15
        deep_bins.append({"lo": hex(max(deep_lo, e << 23)), "hi": hex(min(deep_hi, (e << 23) | FRAC)),
                          "sn": sn, "row_reads": [i, i + 1]})
    assert [b["sn"] for b in deep_bins] == list(range(10, 15))
    tlo, thi = 0x80000000, 0x82206000
    wlo, whi = 0x407ff001, 0x418ab000
    tj = endpoints(tlo, thi, lambda t: ta_index(t, 0x2000), len(ta))
    sj = endpoints(wlo, whi, lambda w: ta_index(w << 1, 0x2040), len(ta))
    assert (tj["first"], tj["last"], sj["first"], sj["last"]) == (1, 137, 1, 135)
    tz = [i for i, r in enumerate(tld) if r[1] == 0]
    bases = sorted({((0xf64 + i) & 0x60) >> 4 for i in tz})
    assert tz == [28, 60, 95] and bases == [0, 2, 4]

    # Check all candidates for both frozen kink ingress ranges. #50's
    # B==0 alternate base is possible only after seeing a signed F1.
    kink_rows = set()
    for lo, hi, shift, bias in ((0xbe800001, 0xbf800000, 19, -0x17d0),
                                (0xbf800001, 0xc0800000, 17, -0x5fc0 + 32)):
        kink_rows.update(33 + 4 * (i + bias) for i in range(lo >> shift, (hi >> shift) + 1))
    signed_f1 = [i for i in sorted(kink_rows) if ext[i + 1] >= 1 << 31]
    assert signed_f1 and all((ext[i] >> 16) & 255 for i in signed_f1)

    w = 0x400000ba
    V = rx_cell(ta[((w << 1) >> 18) - 0x1fff], w)
    assert V == 0x449b0180 and (V & 126) == 0 and ta_index(w << 1, 0x2000) == 1
    kw = 0x3e800000
    kt, kth = kw << 1, s32(kw << 13)
    c0, c1, c2, c3 = tld[(kt >> 19) - 0xf64]
    kv = u32(c0 + ((c1 + ((c2 + ((c3 * kt) >> 32)) * kth >> 32)) * kth >> 32))
    ki = ((kt >> 19) & 0x60) >> 4
    ka = ki + int(kth < s32(kv))
    assert c1 == 0 and not (kv & 254) and (kv, ki, ka) == (0x58aeff01, 2, 3)
    dw = 0xc1000000
    b = 2 * ((dw >> 23) - 375) - 15
    ct = ex8[512 + b]
    y = u32(ct + ((u32(dw << 9) * ct) >> 32))
    di = 255 - ((y >> 16) & 255)
    assert y == 0x0b8aa3b2 and 4 * di == 1020 - ((y >> 14) & 0x3fc) and di == 117
    # Find a real scella_ ingress without relying on numerical equality.
    scella = next(w for w in range(wlo, wlo + 4096)
                   if ((rx_cell(ta[(w >> 17) - 0x203f], w) - 0x40) & 127) == 0)
    rv_sx = [((i + 0x61) & 0xfe) >> 1
             for lo, hi in ((0x3e800001, 0x407ff000), (0xbe800001, 0xbff80000))
             for i in range(lo >> 18, (hi >> 18) + 1)]
    return {
        "deep_sigmoid_bins": deep_bins,
        "ta_r": {"tanh_correction_j": tj, "scella_j": sj, "both_also_read_j_minus_1": True,
                 "tanh_main": endpoints(tlo, thi, lambda t: (t >> 18) - 0x1fff, len(ta)),
                 "sigmoid_main": endpoints(wlo, whi, lambda w: (w >> 17) - 0x203f, len(ta))},
        "other_rv": {
            "tld": endpoints(0x7b201000, 0x7ffffffe, lambda t: (t >> 19) - 0xf64, len(tld)),
            "tld_zero_c1": tz, "kr_bases": bases, "kr_max_with_increment": limits(bases, len(kr), 1),
            "tsr": endpoints(0x744f7001, 0x7627f000, lambda t: (t >> 19) - 0xe89, len(table(s, "tsr_r"))),
            "tl_positive": endpoints(0x3e800001, 0x407ff000, lambda w: (w >> 18) - 0xfa0, len(tl)),
            "tl_negative": endpoints(0xbe800001, 0xbff80000, lambda w: (w >> 18) - 0x2fa0, len(tl)),
            "sx": limits(rv_sx, len(table(s, "sx_r"))),
            "sq": endpoints(0xbff80001, 0xc0fff000, lambda w: (w >> 18) - 0x2ffe, len(table(s, "sq_r")), 4 * 66),
            "ext_below_kink": endpoints(0xbd800001, 0xbe800000, lambda w: 4 * ((w >> 21) - (379 << 2)),
                                        len(ext), 3),
            "ext_kink": limits(kink_rows, len(ext), 3),
            "ext_kink_h": limits([2 * i for i in kink_rows], 2 * len(ext)),
            "ext_deep": endpoints(0xc0800001, 0xc0fff000, lambda w: 675 + (w >> 18) - (385 << 5),
                                  len(ext), 4 * 32),
            "kink_rows_checked": len(kink_rows), "kink_signed_f1_rows": signed_f1,
            "kink_signed_f1_B_min": min((ext[i] >> 16) & 255 for i in signed_f1),
            "ex8_hi_min": hex(min(ex8[:256])),
            "ex8_live_whole_byte_view": {"hi_offsets": [0, 1020, 4], "lo_offsets": [1024, 1534, 2],
                                        "row_word_offsets": list(range(1536, 1553, 4))},
        },
        "witnesses": {
            "sigmoid_deep": {"w": hex(dw), "sn": 11, "old_intermediate_index": 22, "row_reads": [b, b + 1],
                             "Y": hex(y), "hi_index": di, "hi_byte_offset": 4 * di},
            "tanh_correction": {"w": hex(w), "V": hex(V), "j": 1, "prev": 0},
            "scella": {"w": hex(scella), "j": ta_index(scella << 1, 0x2040)},
            "tanh_kr": {"w": hex(kw), "V": hex(kv), "base_row": ki, "row_after_increment_test": ka},
        },
    }


def direct_kfn(sign, bucket, frac_projection):
    # X is u32(w << 9); X>>15 == frac>>6, X>>18 == (frac>>6)>>3.
    i = frac_projection
    if sign:
        constant = 1549087090 if bucket == 15 else 1549087890
        expr = 23637 * i + (i >> 3)
    else:
        constant = 1549090976
        expr = 23637 * i
    assert expr <= MASK and ((expr >> 1) + constant) <= MASK
    return ((expr >> 1) + constant) >> (30 - bucket)


def thumb_exp(s):
    bank = rows(s, "t_xrow")  # source passed here is generated (no byte pointers in these rows)
    assert len(bank) == 12 and all(len(r) == 7 for r in bank)
    eps_len = len(rows(s, "t_eps"))
    assert eps_len == 729
    checks = []
    for sign in (0, 1):
        for bucket, (C, _, _, B, B2, _, _) in enumerate(bank):
            hiword = (((sign << 8) + 118 + bucket) << 23)
            bias = B if sign else B2
            assert bias & 31 == 9
            js = set()
            for w9 in range(hiword >> 9, (hiword >> 9) + (1 << 14)):
                q = u32(bias + C * w9 if sign else bias - C * w9) >> 15
                kb = ror9(q)
                i = kb >> 23
                assert 12 + (kb >> 19) == 16 * i + 12
                js.add(i)
            checks.append({"path": "t_xrow", "sign": sign, "s": bucket, "projection": "w>>9",
                           "projection_values": 1 << 14, "dynamic_low_nibble": 0, "rows": limits(js, 512),
                           "lo": hex(hiword), "hi": hex(hiword | FRAC)})

        for bucket in range(12, 16):
            lo = (((sign << 8) + 118 + bucket) << 23)
            hi = (lo | FRAC) if bucket < 15 else (0xc2aeac3f if sign else 0x42b17215)
            offset, nibble = (4, 8) if sign else (10, 2)
            ks, js = set(), set()
            for i in range(((hi & FRAC) >> 6) + 1):
                kfn = direct_kfn(sign, bucket, i)
                x = 0x8000fbff - kfn if sign else 0x2000fc00 + kfn
                assert 0 <= x <= MASK and x >> 28 == nibble
                kb = ror9(x)
                j = kb >> 23
                assert offset + (kb >> 19) == 16 * j + 12
                ks.add(kfn)
                js.add(j)
            checks.append({"path": "t_xkm" if sign else "t_xkq", "sign": sign, "s": bucket,
                           "lo": hex(lo), "hi": hex(hi), "old_base_bytes": offset, "dynamic_low_nibble": nibble,
                           "projection": "frac>>6", "projection_values": ((hi & FRAC) >> 6) + 1,
                           "kfn": [min(ks), max(ks)], "rows": limits(js, 512)})
    n15 = next(z for z in checks if z["s"] == 15 and z["sign"] == 1)
    assert n15["kfn"][1] == 0xfbff
    assert direct_kfn(1, 15, FRAC >> 6) > 0xfbff  # full binade would not prove nibble 8
    return checks


def thumb(s):
    ep = rows(s, "t_eps")
    sr = rows(s, "t_srow")
    cb = rows(s, "t_crows")
    n = len(ep)
    assert (n, len(sr), len(cb), len(table(s, "t_exp_lo"))) == (729, 56, 131, 512)
    tanh_cor_ix = [728 + i - 226 for i in range(224)]
    tanh_sat_n = [(ep[i][0] >> 8) & 63 for i in tanh_cor_ix]
    pos_sig_cor_ix = [727 + i - 587 for i in range(((0x418aa122 - 0x41580000) >> 15) + 1)]
    pos_sig_sat_n = [(ep[i][0] >> 8) & 127 for i in pos_sig_cor_ix]
    srow_tanh = [(i & 0x41f) for sign in (0, 1) for e in range(120, 124)
                 for i in range(((sign << 8) + e) << 3, (((sign << 8) + e) << 3) + 8)]
    srow_sig = [16 + (i & 0x3f) for sign in (0, 1) for e in range(122, 125)
                for i in range(((sign << 8) + e) << 3, (((sign << 8) + e) << 3) + 8)]
    # t_s = t_t + t_bk0.t_a. Signed-negative t_s starts at -0x1b00000.
    assert s32(0x80000000 + 0x7e500000) == -0x1b00000
    mid_aux = [limits((a, a + (MASK >> sh)), n) for a, sh in ((514, 31), (522, 29), (554, 27))]

    # The deep-sigmoid -8 witness calculation, not an assumed table hit.
    w = 0xc1000000
    ds = (s32(w) >> 23) + 127
    dg = u32(((w & FRAC) + 0x800000) << ds) >> 10
    da = u32(23637 * dg) >> 16
    dk = u32(0xfbff - da)
    assert (ds, dk, dk & 511) == (1, 0xe4ea, 234)
    return {
        "aux_masks_or_high9_bounds": limits(range(512), n),
        "exp_routes": thumb_exp(s),
        "tanh": {
            "high_negative_s": endpoints(-0x1b00000, -1, lambda x: 728 + (x >> 17), n),
            "sgn28_indices": [1, 3], "sat_row_for_q_or_p": 728,
            "sat_step1_rows": limits(tanh_cor_ix, n), "sat_step2_rows": limits([681 + x for x in tanh_sat_n], n),
            "central_t_eps": limits(range(512), n), "t_m1t_bins": [1, 2, 3], "t_m1t_aux_rows": mid_aux,
            "t_srow": limits(srow_tanh, len(sr)),
        },
        "sigmoid": {
            "high_pos": endpoints(0x40000000, 0x4157ffff, lambda w: 727 - ((0x4157ffff - w) >> 16), n),
            "high_pos_sat_row_return": 728,
            "high_pos_sat_t_eps": limits(pos_sig_cor_ix, n),
            "high_pos_sat_t_srow": limits([32 + x for x in pos_sig_sat_n], len(sr)),
            "high_neg_below_bias": endpoints(0xc0000000, 0xc05affff, lambda w: 475 + ((w - 0xc05b0000) >> 16), n),
            "high_neg_sat_row": 475 + 253,
            "high_neg_cbank_rows": limits(range(131), len(cb)),
            "central_pos": endpoints(0x3e800000, 0x3fffffff, lambda w: 383 - ((0x3fffffff - w) >> 16), n),
            "central_neg": endpoints(0xbe800000, 0xbfffffff,
                                     lambda w: 383 - ((u32(0x3fffffff - w) >> 16) & 511), n),
            "t_srow_middle": limits(srow_sig, len(sr)),
        },
        "witness": {"w": hex(w), "t_ds": ds, "t_dk_before_shift": hex(dk), "row": dk & 511, "field": "t_aux"},
    }


def base_edges():
    sq = {i * i % 8 for i in range(8)}
    assert sq == {0, 1, 4} and all(x % 8 not in sq for x in (5, 13, 21, 29, 53, 61, 77))
    # w*(w>>1)==37 mod 2^32 implies odd w==2*k+1; lift the root for k.
    k = 0
    for n in range(1, 33):
        roots = [x for x in (k, k + (1 << (n - 1))) if (x * (2 * x + 1) - 37) % (1 << n) == 0]
        assert len(roots) == 1
        k = roots[0]
    assert k == 0xa3b1f253 and k >= 1 << 31
    return {"square_mod_8": sorted(sq), "odd_product_37_root_for_k_mod_2p32": hex(k)}


def compute():
    raw = generate()
    pin = pinned_inputs()
    facts = []
    for name, src in raw.items():
        facts.append((rv(pin[name]), thumb(src.decode("ascii"))))
    assert all(v == facts[0] for v in facts)
    rv_info, t_info = facts[0]
    return {"sources_sha256": {k: sha(v) for k, v in raw.items()},
            "input_sha256": {k: v[1] for k, v in INPUTS.items()},
            "rv": rv_info, "thumb": t_info, "base_only_dead_edges": base_edges(),
            "scope": "Finite index proof given the documented CFG intervals and pinned ABI; not full C11 or RNE proof."}


def main():
    facts = compute()
    json_write("indices.json", facts)
    print("Index facts agree for all three sources; Thumb exp:",
          sum(d["projection_values"] for d in facts["thumb"]["exp_routes"]), "projected words.")
    print(facts["rv"]["witnesses"], facts["thumb"]["witness"])


if __name__ == "__main__":
    main()
