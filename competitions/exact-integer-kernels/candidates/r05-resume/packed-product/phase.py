"""Synthesize an operand phase by inverting its slope modulo the rounding lattice."""
import argparse
import hashlib
import json
from fractions import Fraction as Fr

from center import eb
from generate import DIR, LO, H, MASK


def fit(s, p_init, frac, lim, q, cap):
    d = s & -s
    mod = q // d
    inv = pow(s // d, -1, mod)
    near = round((frac - p_init) / d)
    # For each nearby representable phase, enumerate all 16-bit preimages.
    for i in range(cap // d + 2):
        for k in (near + i, near - i):
            if abs(p_init + k*d - frac) > cap:
                continue
            for lo in range((inv * k) % mod, 65536, mod):
                p = (p_init + s * lo) & MASK
                if p <= lim:
                    return lo, p
    return None


def synthesize(b):
    n, f = 1 << b, 16 - b
    F, q = 1 << f, f + 15
    Q = 1 << q
    guard = Fr(9, 64) if b == 12 else Fr(5, 64)
    g = [F + round(Fr(F * (2*k + 17)**2, 8*H)) for k in range(n-16, -1, -16)]
    werr = (Fr(1, 2*F) + Fr(15*n, 2*H) + Fr(n**3, 6*H**2) / (1 - Fr(n, H)))
    rows, drops, max_err = [], {}, Fr(0)
    for j in range(H // n):
        top = eb(j*n)[1]
        a, b1 = eb((j+1)*n)
        e = -3 if top < Fr(1, 4) else -2
        assert Fr(1, 8) < a <= top < Fr(1, 2)
        if a < Fr(1, 1 << -e):
            drops[j] = "output-binade crossing (including its extra endpoint)"
            rows.append((0, 0))
            continue
        ml, mh = a * (1 << (23-e)), b1 * (1 << (23-e))
        assert round(ml/256) == round(mh/256)
        w_end = LO + (j+1)*n - 1
        ml += Fr(1, 2)
        mh += Fr(1, 2)
        s0 = round((ml - Fr(1, 2))/256)
        for ss in (s0, s0-1, s0+1):
            if not 32768 <= ss < 65536:
                continue
            eps_s = max(abs(Fr(ss, 32768) - (x-Fr(1, 2))/H) for x in (ml, mh))
            err = werr * (mh-Fr(1, 2))/H + eps_s * (n-1 + Fr(max(g), F))
            lim = MASK - ss * ((n-1)*F + max(g))
            if lim < 0 or err >= guard:
                continue
            ip = (ss * ((ss<<16) - F*w_end)) & MASK
            # Try tight phase choices first; domain proof uses the actual choice.
            cap = int(min(Fr(1, 64), guard - err) * Q) - 1
            found = fit(ss, ip, (ml % 1)*Q, lim, Q, cap)
            if found is not None:
                bias, p0 = found
                assert p0 == (ip + ss*bias) & MASK
                base_m = round(ml - Fr(p0, Q))
                eps_p = max(abs(base_m + Fr(p0, Q) - x) for x in (ml, mh))
                assert err + eps_p < guard
                max_err = max(max_err, err + eps_p)
                rows.append(((ss << 16) | bias, ((126+e) << 23) + base_m))
                break
        else:
            drops[j] = "no packed phase fitting the low product and rounding guard"
            rows.append((0, 0))

    tables = """static const uint8_t pp_warp[%s] = {
%s
};
static const struct { uint32_t pack, base; } pp_row[%s] = {
%s
};""" % (
        len(g), "\n".join("    " + ",".join(f"{v:2}" for v in g[i:i + 16]) + ","
                          for i in range(0, len(g), 16)),
        len(rows), "\n".join(f"    {{0x{p:08x}u, 0x{y:08x}u}}," for p, y in rows),
    )
    src = (DIR / "phase.in.c").read_text(encoding="ascii").replace("@TABLES@", tables)
    gp = int(guard*Q)
    subs = {"B": b, "WMASK": len(g)-1, "F": f, "Q": q, "GS": 32-q,
            "GUARD": f"0x{gp:x}", "CUT": f"0x{((Q-2*gp)<<(32-q)):08x}"}
    for key, value in subs.items():
        src = src.replace(f"@{key}@", str(value))
    out = DIR / f"phase-b{b}.c"
    out.write_bytes(src.encode("ascii"))
    rep = {
        "source": out.name, "sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
        "word_domain": ["bf800000", "bfffffff"], "miss": 0,
        "row_bits": b, "output_q": q, "operand_q": f,
        "disabled_rows": drops, "data_bytes": len(g) + 8*len(rows),
        "guard_ulp": str(guard), "proved_max_error_ulp": float(max_err),
        "warp_operand_error_words_exact": str(werr),
    }
    text = json.dumps(rep, indent=2) + "\n"
    out.with_suffix(".json").write_bytes(text.encode("ascii"))
    print(text, end="")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bits", type=int, choices=(11, 12), default=12)
    synthesize(p.parse_args().bits)
