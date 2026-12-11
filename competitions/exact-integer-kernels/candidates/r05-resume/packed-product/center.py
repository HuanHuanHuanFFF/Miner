"""A one-record-instead-of-two exp kernel: the center's high bits are its slope."""
import argparse
import hashlib
import json
from decimal import Decimal as Dec, localcontext
from fractions import Fraction as Fr

from generate import H, DIR


def eb(k):
    with localcontext() as c:
        c.prec = 72
        y = (-1 - Dec(k) / H).exp()
        return Fr(y.next_minus()), Fr(y.next_plus())


def build(b):
    # Coverage/bounds based purely on aligned binades, no evaluation corpus.
    n = 1 << b
    nr = H // n
    f = 16 - b
    q = f + 15
    F = 1 << f
    Q = 1 << q
    guard = Fr(9, 64) if b == 12 else Fr(5, 64)
    # Origin is one input step beyond each row. r = (~w)%n + 1.
    # Pre-adding F folds that step into the shared residual lookup.
    g = [F + round(Fr(F * (2 * k + 17)**2, 8 * H))
         for k in range(0, n, 16)]
    assert 0 <= min(g) <= max(g) < 256
    werr = (Fr(1, 2 * F) + Fr(15 * n, 2 * H)
            + Fr(n**3, 6 * H**2) / (1 - Fr(n, H)))
    rows = []
    dropped = {}
    max_err = Fr(0)
    for j in range(nr):
        top = eb(j * n)[1]
        a, d = eb((j + 1) * n)
        e = -3 if top < Fr(1, 4) else -2
        assert Fr(1, 8) < a <= top < Fr(1, 2)
        if not a >= Fr(1, 1 << -e):
            dropped[j] = "output-binade crossing (including its extra endpoint)"
            rows.append(0)
            continue
        ml, mh = a * (1 << (23 - e)), d * (1 << (23 - e))
        # m keeps the implicit mantissa bit for slope extraction. Its parity
        # carries the exponent via XOR of bit 31, while its low byte remains
        # a sub-ULP phase. Quantize the center in this parity class.
        msb_flip = int(e == -3)
        m = 2 * round((ml + Fr(1, 2)) * 128 - Fr(msb_flip, 2)) + msb_flip
        assert m == 2 * round((mh + Fr(1, 2)) * 128 - Fr(msb_flip, 2)) + msb_flip
        s = (m + 0x8000) >> 16
        if not (0x80000000 <= m < 0xFFFF8000 and 32768 <= s < 65536):
            dropped[j] = "center or derivative out of range"
            rows.append(0)
            continue
        pmax = ((m % 256) << (q - 8)) + s * ((n - 1) * F + max(g))
        if pmax >= (1 << 32):
            dropped[j] = "low product would lose output bits"
            rows.append(0)
            continue
        eps_s = max(abs(Fr(s, 32768) - a / H) for a in (ml, mh))
        emax = Fr(1, 256) + werr * mh / H + eps_s * (n - 1 + Fr(max(g), F))
        assert emax < guard, (j, float(emax))
        max_err = max(max_err, emax)
        rows.append(m)
    tables = """static const uint8_t pp_warp[%s] = {
%s
};
static const uint32_t pp_center[%s] = {
%s
};""" % (
        len(g), "\n".join("    " + ",".join(f"{v:2}" for v in g[i:i+16]) + ","
                          for i in range(0, len(g), 16)), len(rows),
        "\n".join("    " + ",".join(f"0x{v:08x}u" for v in rows[i:i+8]) + ","
                  for i in range(0, len(rows), 8)),
    )
    tmpl = (DIR / "center.in.c").read_text(encoding="ascii").replace("@TABLES@", tables)
    gp = int(guard * Q)
    subs = {
        "B": b, "MASK": n - 1, "F": f, "PS": q - 8, "Q": q, "GS": 32 - q,
        "GUARD": f"0x{gp:x}", "CUT": f"0x{((Q - 2*gp) << (32-q)):08x}",
    }
    for var, replacement in subs.items():
        tmpl = tmpl.replace(f"@{var}@", str(replacement))
    out = DIR / f"center-b{b}.c"
    out.write_bytes(tmpl.encode("ascii"))
    rep = {
        "source": out.name, "sha256": hashlib.sha256(out.read_bytes()).hexdigest(),
        "word_domain": ["bf800000", "bfffffff"], "miss": 0,
        "row_bits": b, "output_q": q, "operand_q": f,
        "disabled_rows": dropped, "data_bytes": len(g) + 4 * len(rows),
        "guard_ulp": str(guard), "proved_max_error_ulp": float(max_err),
        "warp_operand_error_words_exact": str(werr),
    }
    text = json.dumps(rep, indent=2) + "\n"
    out.with_suffix(".json").write_bytes(text.encode("ascii"))
    print(text, end="")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bits", type=int, choices=(11, 12), default=12)
    build(p.parse_args().bits)
