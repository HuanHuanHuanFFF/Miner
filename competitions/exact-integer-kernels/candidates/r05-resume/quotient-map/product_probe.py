"""Next experiment: oracle-free projective rank from two dyadic digit factors.

Uses only integer interval arithmetic at query time. Decimal is confined to
generating and certifying factor tables. Python bigint costs are NOT target
costs; this gives the precision/space gate before writing a target decoder.

    python -B product_probe.py
"""

import ctypes as ct
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR, localcontext
import json
from pathlib import Path
import struct
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

from quotient import DLL, HERE, N, PARENT, PARENT_SHA, SS, gcc, sha


HI_BITS, Q = 11, 31
LO_BITS = 23 - HI_BITS
EXPONENTS = (-31, -24, -16, -12, -8, -4, -2, -1, 0)
STRIDE = 4096
OFFSETS = (0, 1, STRIDE // 2, STRIDE - 1)
INF = 0x7f800000


def digit_floor(t, scale):
    """floor(scale*(1-exp(-t))), certified with Decimal outward bounds."""
    if not t:
        return 0
    # t is dyadic with denominator <= 2**54 on this experiment. Its decimal
    # expansion is exact at precision 80. Decimal.exp itself is correctly
    # rounded even under a non-RNE context; next_plus/minus strictly enclose it.
    with localcontext() as c:
        c.prec = 80
        p = t.copy_negate().exp()
        below, above = p.next_minus(), p.next_plus()
        c.rounding = ROUND_FLOOR
        lower = (Decimal(1) - above) * scale
        c.rounding = ROUND_CEILING
        upper = (Decimal(1) - below) * scale
        lo, hi = lower.to_integral_value(rounding=ROUND_FLOOR), upper.to_integral_value(rounding=ROUND_FLOOR)
        assert lo == hi, (t, lo, hi)
        return int(lo)


def factors(e):
    with localcontext() as c:
        c.prec = 80
        scale = 1 << (Q - e)
        div = 1 << (23 - e)
        a = [digit_floor(Decimal(N + (i << LO_BITS)) / div, scale) for i in range(1 << HI_BITS)]
        b = [digit_floor(Decimal(j) / div, scale) for j in range(1 << LO_BITS)]
        return a, b


def product_interval(a, b, shift):
    # 1-e^-(h+l) = A+B-AB in normalized coordinates (A,B in [0,1]).
    # On the true rectangle both partials in scaled coordinates are [0,1].
    # Less than 2 scaled units are lost to the two digit floors, less than
    # 1 more to this floor. Ceil the subtracted low product to round down.
    unit = 1 << shift
    p = a * b + unit - 1
    assert 0 <= a+b < 1 << 32 and p < 1 << 64
    lower = a + b - (p >> shift)
    return lower, lower + 3


def rne_ratio(n, d):
    """Pack positive n/d to binary32 from exact integers, including ties."""
    assert n >= 0 and d > 0
    if not n:
        return 0
    e = n.bit_length() - d.bit_length()
    below = n < (d << e) if e >= 0 else (n << -e) < d
    if below:
        e -= 1
    if e > 127:
        return INF
    step = max(-149, e - 23)
    if step < 0:
        n <<= -step
    else:
        d <<= step
    f, r = divmod(n, d)
    f += (r << 1) > d or ((r << 1) == d and f & 1)
    return f if e < -126 else ((e+126) << 23) + f


def decode(p, scale, which):
    """Same unrounded p=e^(-|x|) bound feeds all five sign/function maps."""
    assert 0 < p <= scale
    if which == 0:
        return rne_ratio(scale, scale+p)      # sigmoid(+)
    if which == 1:
        return rne_ratio(p, scale+p)          # sigmoid(-)
    if which == 2:
        u, v = scale*scale, p*p
        return rne_ratio(u-v, u+v)            # both signs via sign of x
    if which == 3:
        return rne_ratio(scale, p)            # exp(+)
    if which == 4:
        return rne_ratio(p, scale)            # exp(-)
    raise ValueError(which)


def pade_product_interval(a, m_lo, e):
    """Drop the entire B table: exact rational endpoints for p=e^-|x|.

    With t=m_lo/2**(23-e), r=(2-t)/(2+t) <= exp(-t) <= r+t**3/12.
    Because S*t**3/12 <= 1/48 for the fixed cut and e<=0, grant the
    upper endpoint another 1/(48*S) without any cubic at query time.
    """
    assert e <= 0
    scale = 1 << (Q-e)
    two = 1 << (24-e)
    rn, rd = two-m_lo, two+m_lo
    return ((scale-a-1)*rn, scale*rd), (48*(scale-a)*rn+rd, 48*scale*rd)


def shared_lattice():
    """One absolute lattice [0,2) in steps 2^-11, not a table per exponent."""
    with localcontext() as c:
        c.prec = 80
        return [0] + [
            digit_floor(Decimal(i) / (1 << HI_BITS), 1 << (Q+HI_BITS-(i.bit_length()-1)))
            for i in range(1, 2 << HI_BITS)
        ]


def shared_product_interval(tab, mant, e):
    """An exponent-local scale on a shared absolute H; no stored low digit."""
    frac_bits = 23-e-HI_BITS
    index = mant >> frac_bits
    low = mant - (index << frac_bits)
    if index:
        assert index.bit_length()-1-HI_BITS == e
    a = tab[index]
    scale = 1 << (Q-e)
    two = 1 << (24-e)
    rn, rd = two-low, two+low
    # t < min(2^-HI_BITS, 2^(e+1)); thus t^3/12 lies below 1/err_den.
    # At the lattice origin H=0 the high factor is identically 1, no Q error.
    err_den = 12 << (3*max(HI_BITS, -1-e))
    base = scale*rd
    return ((scale-a-int(index != 0))*rn, base), (
        (scale-a)*rn*err_den+base, base*err_den)


def cost_table(vals, linear, shift):
    """Range-only estimate for a table of offsets from a free linear digit."""
    err = [linear(i) - v for i, v in enumerate(vals)]
    assert err == sorted(err) and min(err) >= 0
    width = (max(err) - min(err)).bit_length()
    return {"len": len(vals), "raw_u32_bytes": 4*len(vals), "lo": min(err), "hi": max(err),
            "stored_fixed_bits_per_entry_free_bias": width,
            "packed_payload_bytes_free_bias": (len(vals)*width+7)//8,
            "distinct_deficits": len(set(err)), "Q": shift}


def worker(build):
    assert sha(PARENT) == PARENT_SHA
    source = build / ("oracle" + DLL)
    gcc(build, "-DEIK_SEL=1", "-include", "stdint.h", PARENT, "-o", source)
    lib = ct.CDLL(str(source))
    sig, tanh, exp = lib.eik_sigmoid, lib.eik_tanh, lib.eik_exp
    for fn in (sig, tanh, exp):
        fn.argtypes = [ct.c_uint32]
        fn.restype = ct.c_uint32
    lattice = shared_lattice()
    r = {"name": "dyadic product-deficit factors and B-free Pade; development diagnostics only",
         "per_exponent": {}, "parent_sha256": PARENT_SHA, "seed": None,
         "Q": Q, "hi_bits": HI_BITS, "exponents": EXPONENTS,
         "word_grid": {"stride": STRIDE, "offsets": OFFSETS},
         "pade_shared_lattice_u32_bytes": 4*len(lattice),
         "pade_shared_lattice_sha256": sha(struct.pack(f"<{len(lattice)}I", *lattice))}
    for e in EXPONENTS:
        a, b = factors(e)
        x_hi = (e+127) << 23
        scale = 1 << (Q-e)
        accepted = dict.fromkeys(SS, 0)
        misses = dict.fromkeys(SS)
        accepted_pade = dict.fromkeys(SS, 0)
        misses_pade = dict.fromkeys(SS)
        accepted_shared = dict.fromkeys(SS, 0)
        misses_shared = dict.fromkeys(SS)
        n = 0
        digest, digest_pade, digest_shared = [], [], []
        for i in range(0, N, STRIDE):
            for j in OFFSETS:
                m = i + j
                x = x_hi + m
                m_lo = m & ((1 << LO_BITS)-1)
                aa = a[m >> LO_BITS]
                floor, ceil = product_interval(aa, b[m_lo], Q-e)
                plo, phi = pade_product_interval(aa, m_lo, e)
                slo, shi = shared_product_interval(lattice, N+m, e)
                assert 0 <= floor <= ceil < scale
                n += 1
                xneg = x | 0x80000000
                refs = (sig(x), sig(xneg), tanh(x), exp(x), exp(xneg))
                for k, (name, ref) in enumerate(zip(SS, refs, strict=True)):
                    lo, hi = sorted((decode(scale-floor, scale, k), decode(scale-ceil, scale, k)))
                    assert lo <= ref <= hi, (name, f"0x{x:08x}", hex(lo), hex(ref), hex(hi))
                    if lo == hi:
                        accepted[name] += 1
                    elif misses[name] is None:
                        misses[name] = {"positive_magnitude_word": f"0x{x:08x}",
                                        "lo": f"0x{lo:08x}", "hi": f"0x{hi:08x}",
                                        "reference": f"0x{ref:08x}", "d_interval": [floor, ceil]}
                    digest.append(struct.pack("<IIII", x, lo, hi, ref))
                    lo_pade, hi_pade = sorted((decode(*plo, k), decode(*phi, k)))
                    assert lo_pade <= ref <= hi_pade, (name, f"0x{x:08x}", hex(lo_pade), hex(ref), hex(hi_pade))
                    if lo_pade == hi_pade:
                        accepted_pade[name] += 1
                    elif misses_pade[name] is None:
                        misses_pade[name] = {"positive_magnitude_word": f"0x{x:08x}",
                                             "lo": f"0x{lo_pade:08x}", "hi": f"0x{hi_pade:08x}",
                                             "reference": f"0x{ref:08x}"}
                    digest_pade.append(struct.pack("<IIII", x, lo_pade, hi_pade, ref))
                    lo_shared, hi_shared = sorted((decode(*slo, k), decode(*shi, k)))
                    assert lo_shared <= ref <= hi_shared, (name, f"0x{x:08x}", hex(lo_shared), hex(ref), hex(hi_shared))
                    if lo_shared == hi_shared:
                        accepted_shared[name] += 1
                    elif misses_shared[name] is None:
                        misses_shared[name] = {"positive_magnitude_word": f"0x{x:08x}",
                                               "lo": f"0x{lo_shared:08x}",
                                               "hi": f"0x{hi_shared:08x}",
                                               "reference": f"0x{ref:08x}"}
                    digest_shared.append(struct.pack("<IIII", x, lo_shared, hi_shared, ref))
        r["per_exponent"][e] = {"factor_table_sha256": sha(struct.pack(f"<{len(a)+len(b)}I", *a, *b)),
                                 "word_intervals_sha256": sha(b"".join(digest)),
                                 "pade_word_intervals_sha256": sha(b"".join(digest_pade)),
                                 "pade_shared_word_intervals_sha256": sha(b"".join(digest_shared)),
                                 "words_per_function_sign": n, "accept_counts": accepted, "first_ambiguities": misses,
                                 "accept_counts_B_free_pade": accepted_pade, "first_ambiguities_B_free_pade": misses_pade,
                                 "accept_counts_shared_lattice": accepted_shared, "first_ambiguities_shared_lattice": misses_shared,
                                 "A": cost_table(a, lambda i: (N+(i << LO_BITS)) << (Q-23), Q-e),
                                 "B": cost_table(b, lambda j: j << (Q-23), Q-e)}
        print(e, accepted, "B-free:", accepted_pade, "shared:", accepted_shared, file=sys.stderr, flush=True)
    r["raw_factor_bytes_across_measured_exponents"] = sum(
        s[t]["raw_u32_bytes"] for s in r["per_exponent"].values() for t in ("A", "B"))
    r["packed_factor_payload_only_bytes_across_measured_exponents"] = sum(
        s[t]["packed_payload_bytes_free_bias"] for s in r["per_exponent"].values() for t in ("A", "B"))
    r["pade_packed_A_only_bytes_across_measured_exponents"] = sum(
        s["A"]["packed_payload_bytes_free_bias"] for s in r["per_exponent"].values())
    (HERE / "product-receipt.json").write_text(json.dumps(r, indent=2) + "\n", encoding="ascii")


def selftest():
    assert rne_ratio(1, 2) == 0x3f000000 and rne_ratio(1, 1) == 0x3f800000
    assert rne_ratio((1 << 24)+1, 1 << 24) == 0x3f800000
    assert rne_ratio((1 << 24)+3, 1 << 24) == 0x3f800002
    assert rne_ratio(1, 1 << 150) == 0x0
    assert rne_ratio(3, 1 << 150) == 0x2
    assert rne_ratio((1 << 24)-1, 1 << 150) == 0x00800000
    assert rne_ratio(((1 << 25)-1) << 103, 1) == INF


if __name__ == "__main__":
    selftest()
    if len(sys.argv) == 2:
        path = Path(sys.argv[1]).resolve()
        assert path.parent == HERE
        worker(path)
    else:
        assert len(sys.argv) == 1
        with TemporaryDirectory(prefix="product-", dir=HERE) as name:
            sp.run([sys.executable, "-B", __file__, name], check=True)
