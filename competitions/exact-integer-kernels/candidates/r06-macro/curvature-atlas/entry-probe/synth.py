"""Recreate the parent atlas; certify lookup and the shipped integer stages."""

from bisect import bisect_right
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
sys.path.insert(0, str(HERE.parent))
from screen import C, D, F, M, normal, p2, exp_box, width_in_words

B = 1 << 18
MASK = (1 << 32) - 1
BIAS8 = 128 - 16
PARENT_PARAMS = "b8175482924b625dda972181bd7ad26b4411ef7ab1788763ca5dbdca383834fe"
HEADER_HASH = "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
REF_HASH = "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"


def digest(b):
    return sha256(b).hexdigest()


def fixed_files():
    root = ROOT / ".runtime/eik-r01"
    h, ref = root / "eik.h", root / "template.c"
    assert digest(h.read_bytes()) == HEADER_HASH and digest(ref.read_bytes()) == REF_HASH
    return h, ref


def oriented_q(sign, eoff, i):
    q = ((2 * M - i) if sign else (M + i)) << eoff
    return (q ^ (MASK if sign else 0)) & MASK


def bound_nearest(lo, hi, q):
    n = round((lo + hi) * q / 2)
    err = max(abs(F(n, q) - lo), abs(F(n, q) - hi))
    return n, err


def atlas():
    rows, params, edges = [], [], set()
    directory, stats = [0] * 4096, {}
    bound, worst = F(0), None
    max_u_lo, max_u_hi = 0, 0
    two_tiles, valid_buckets, skipped_words, cross_rows, tail_rows = 0, 0, 0, 0, 0
    width_min_x = F(1)

    tc = [F(2 * i + 1, 128) for i in range(64)] + [F(1)]
    cf = [2 * C / 3 * t * (t - 1) * (2 * t - 1) for t in tc]
    cubic = [16 + round(256 * y) for y in cf]
    cubic_error = max(abs(F(n - 16, 256) - y) for n, y in zip(cubic, cf))
    # Max |G3'| is 7/24 on [0,1]; last entry is used only at t=1.
    cubic_error += (2 * C / 3) / 128

    for sign in (0, 1):
        for e in range(-3, 3):
            eoff = e + 3
            start, dx = (-p2(e + 1) if sign else p2(e)), p2(e - 23)
            i = 0
            id0 = len(rows)
            starts = []
            while i < M:
                x = start + i * dx
                a, b = normal(x)
                w = width_in_words((a + b) / 2, dx)
                assert 0 < w < M
                q0 = oriented_q(sign, eoff, i)
                starts.append(i)
                if i + w > M:
                    tail_rows += 1
                    skipped_words += M - i
                    rows.append((q0, 0, 0, 0))
                    break

                assert w * dx > F(1, 256)
                width_min_x = min(width_min_x, w * dx)
                qlo, qhi = (v - 1 for v in exp_box(w * dx / 2))
                if b * (1 + qhi) ** 2 >= 2 * M:
                    cross_rows += 1
                    skipped_words += w
                    rows.append((q0, 0, 0, 0))
                    i += w
                    continue

                shift = max(0, w.bit_length() - 16)
                u = w - 1
                n = u >> shift
                R = ((1 << 32) << shift) // w
                assert 0 < R < (1 << 19) and n * R <= MASK and shift < 4
                ferr = F((1 << shift) - 1, w) + F(n, 1 << 32) + F(1, 1 << 17)
                gap2 = max(abs(a * qlo**2 - D), abs(b * qhi**2 - D))
                gap3 = max(abs(a * qlo**3 - C), abs(b * qhi**3 - C))
                err = gap2 / 2 + gap3 / 12 + b * qhi**4 / (12 * (1 - qhi))
                err += (2 * D + 2 * C / 3) * ferr

                # Derive the exponent from an independently enclosed exact value.
                val, _ = exp_box(x)
                eo = val.numerator.bit_length() - val.denominator.bit_length()
                eo -= val < p2(eo)
                assert val * p2(23 - eo) == a and 0 < eo + 127 < 255
                base, berr = bound_nearest(a - M, b - M, 256)
                slope, serr = bound_nearest(a * ((1 + qlo)**2 - 1) / w,
                                            b * ((1 + qhi)**2 - 1) / w, 1 << 26)
                assert 0 <= base <= (1 << 31) and 0 < slope <= MASK
                alo, ahi = u * (slope & 8191), u * (slope >> 13)
                assert alo <= MASK and ahi + (alo >> 13) + 16 <= MASK
                max_u_lo, max_u_hi = max(max_u_lo, alo), max(max_u_hi, ahi)
                # Affine product and the parabolic term each round to nearest Q8.
                err += berr + u * serr + F(2, 512) + cubic_error
                assert err < F(1, 32), (sign, e, i, w, float(err))
                if err > bound:
                    bound, worst = err, (sign, e, i, w)
                rows.append((q0, base + BIAS8, slope, ((eo + 127) << 23) | (shift << 19) | R))
                params.append([sign, e, i, w, shift, R])
                i += w

            # Negative natural binades supply i=1..M, not i=0..M-1.
            # The original affine certificate is half-open at i=M: never extrapolate.
            if sign and i == M:
                starts.append(M)
                rows.append((oriented_q(sign, eoff, M), 0, 0, 0))
                tail_rows += 1
            for x in starts + [M]:
                for j in (x - 1, x, x + 1):
                    f = M - j if sign else j
                    if 0 <= f < M:
                        edges.add((sign << 31) | ((e + 127) << 23) | f)
            for b in range((M << eoff) >> 18, (2 * M << eoff) >> 18):
                step = B >> eoff
                f0 = (b * B >> eoff) - M
                imin = M - f0 - step + 1 if sign else f0
                imax = imin + step - 1
                l = bisect_right(starts, imin) - 1
                h = bisect_right(starts, imax) - 1
                assert 0 <= l <= h <= l + 1
                cut = (starts[h] - imin) << eoff if l < h else B
                assert 0 < cut <= B and id0 + h < 4096
                entry = ((id0 + l) << 18) + B - cut
                directory[b | (sign << 11)] = entry
                two_tiles += h - l
                valid_buckets += 1
                # d is a monotone arithmetic progression even in the negative binades.
                # Check extremes and both sides of the only possible transition.
                around_cut = [starts[h] - 1, starts[h]] if l < h else []
                for j in [imin, imax] + around_cut:
                    d = oriented_q(sign, eoff, j) & (B - 1)
                    assert ((entry + d) >> 18) == id0 + bisect_right(starts, j) - 1
                assert entry + B - 1 <= MASK
            stats[f"{'-' if sign else '+'}{e}"] = [len(starts), id0]

    original = json.loads((HERE.parent / "result.json").read_bytes())["normalized_width"]
    params_sha = digest(json.dumps(params, separators=(",", ":")).encode("ascii"))
    assert params_sha == PARENT_PARAMS == original["tile_params_sha256"]
    assert len(params) == original["tiles"]
    assert sum(v[3] for v in params) == original["candidate_input_words"]
    assert skipped_words == original["skipped_input_words"]
    assert valid_buckets == 4032 and len(rows) == len(params) + cross_rows + tail_rows
    report = {
        "parent_screen_sha256": digest((HERE.parent / "screen.py").read_bytes()),
        "parent_result_sha256": digest((HERE.parent / "result.json").read_bytes()),
        "parent_tile_parameters_sha256": params_sha,
        "atlas_range": "both signs; magnitude in [1/8,8); negative natural endpoints outside original half-open tiles are rejected",
        "tiles": len(params), "represented_oriented_grid_words": original["candidate_input_words"],
        "candidate_binary32_words": original["candidate_input_words"] - sum(
            1 for s, _, i, *_ in params if s and i == 0),
        "rows": len(rows), "crossing_reject_rows": cross_rows, "tail_reject_rows": tail_rows,
        "buckets": valid_buckets, "buckets_needing_conditional_increment": two_tiles,
        "maximum_tile_transitions_per_bucket": 1, "minimum_non_tail_width_real": float(width_min_x),
        "strict_absolute_error_ulp_upper_ceiling": "1/32",
        "max_computed_error_ulp_upper_rounded_up_1e12": -((-bound * 10**12) // 1) / 10**12,
        "worst_error_tile": worst, "affine_partial_product_max": [max_u_lo, max_u_hi],
        "table_bytes": len(directory) * 4 + len(rows) * 16 + len(cubic),
        "table_bytes_by_role": {"directory": len(directory) * 4, "rows": len(rows) * 16, "cubic": len(cubic)},
        "rows_by_sign_log2_magnitude": stats,
    }
    return directory, rows, cubic, sorted(edges), report


def c_array(values, cols=8):
    return "\n".join("    " + ", ".join(f"{n}u" for n in values[i:i + cols]) + ","
                     for i in range(0, len(values), cols))


def generate(a):
    d, rows, cub, _, report = a
    data = "/* Generated by synth.py; no scored data. */\n"
    data += f"static const uint32_t directory[{len(d)}] = {{\n{c_array(d)}\n}};\n"
    data += "struct tile { uint32_t origin, base, slope, ctrl; };\n"
    data += f"static const struct tile tiles[{len(rows)}] = {{\n"
    data += "".join("    {" + ", ".join(f"{x}u" for x in r) + "},\n" for r in rows) + "};\n"
    data += f"static const uint8_t cubic[{len(cub)}] = {{\n{c_array(cub)}\n}};\n\n"
    source = data.encode("ascii") + (HERE / "kernel.c").read_bytes()
    return source, {**report, "generated_source_bytes": len(source), "generated_source_sha256": digest(source)}


def model(w, a):
    """Return the exact C32 result and route, including locator carry."""
    e = ((w >> 23) & 255) - 124
    if not 0 <= e < 6:
        return 0, "scope", False
    directory, rows, cubic, *_ = a
    sign = w >> 31
    q = ((w & (M - 1)) | M) << e
    oq = q ^ (MASK if sign else 0)
    entry = directory[(q >> 18) | (sign << 11)]
    k = (entry + (oq & (B - 1))) >> 18
    carry = k != entry >> 18
    origin, base, slope, ctrl = rows[k]
    if not ctrl:
        return 0, "no-tile", carry
    u = ((oq - origin) & MASK) >> e
    t = (((u >> ((ctrl >> 19) & 3)) * (ctrl & 524287) >> 15) + 1) >> 1
    # Independently use the full product in Python.
    inc = (u * slope + (1 << 17)) >> 18
    z = base + inc - ((t * (65536 - t) + 32768) >> 16) + cubic[t >> 10]
    assert 0 <= z <= (1 << 31) + 128 + 8
    if ((z - 8) & 255) > 240:
        return 0, "midpoint", carry
    return (ctrl & 0x7f800000) + (z >> 8), "hit", carry


if __name__ == "__main__":
    assert not sys.argv[1:]
    src, receipt = generate(atlas())
    (HERE / "atlas-generated.c").write_bytes(src)
    (HERE / "synthesis.json").write_bytes((json.dumps(receipt, indent=2) + "\n").encode("ascii"))
    print(json.dumps(receipt, indent=2))
