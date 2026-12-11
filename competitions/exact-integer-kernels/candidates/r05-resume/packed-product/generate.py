"""Build and certify the shared nonlinear warp + packed phase/slope exp probe."""
import hashlib
import json
from decimal import Decimal as Dec, localcontext
from fractions import Fraction as Fr
from pathlib import Path

DIR = Path(__file__).resolve().parent
LO, ROW, ROWS, STEP = 0xBF800000, 8192, 1024, 16
F, Q, H, MASK = 32, 1 << 20, 1 << 23, (1 << 32) - 1
GUARD = Fr(9, 64)


def exp_bounds(j, t):
    # Exact conversion of t/2**23, then correctly rounded Decimal.exp.
    # Decimal.exp is always round-to-nearest-even; use its two adjacent
    # representables, not a presumed directed Decimal.exp.
    with localcontext() as ctx:
        ctx.prec = 72
        x = -1 - Dec(j * ROW + t) / H
        y = x.exp()
        return Fr(y.next_minus()), Fr(y.next_plus())


def warp():
    # 2 * midpoint in residual-word coordinates. Store g ~= F*r*r/(2*H).
    return [round(Fr(F * (2 * (k - ROW // 2) + STEP - 1) ** 2, 8 * H))
            for k in range(0, ROW, STEP)]


def generate():
    g = warp()
    assert 0 <= min(g) <= max(g) < 256
    werr = (Fr(1, 2 * F) + Fr((STEP - 1) * ROW, 4 * H)
            + Fr((ROW // 2) ** 3, 6 * H**2) / (1 - Fr(ROW // 2, H)))
    max_error = Fr(0)
    row = []
    misses = {}
    for j in range(ROWS):
        cword = LO + j * ROW + ROW // 2
        ac = cword + (cword >> 1)
        top = exp_bounds(j, 0)[1]
        bot = exp_bounds(j, ROW - 1)[0]
        a, b = exp_bounds(j, ROW // 2)
        # Only these two binades are possible on [-2,-1].
        e = -3 if top < Fr(1, 4) else -2
        assert Fr(1, 8) < bot <= top < Fr(1, 2)
        if not bot >= Fr(1, 1 << -e):
            misses[j] = "output-binade crossing"
            row.append((0, 0))
            continue
        dl, dh = a * (1 << (23 - e)), b * (1 << (23 - e))
        scale = Fr(Q, F * H)
        s = round(dl * scale)
        assert s == round(dh * scale)
        if not 0 < s < 65536:
            misses[j] = "slope out of range"
            row.append((0, 0))
            continue
        # Raw-U32 recurrence at cword; choose an anchor so the modulo
        # value is an ordinary nonnegative fixed-point integer in this row.
        z = Fr(3, 2) - Fr(s * F, Q)
        dlta_lo = min(-z * (ROW // 2), z * (ROW // 2 - 1)) - Fr(1, 2)
        dlta_hi = max(-z * (ROW // 2), z * (ROW // 2 - 1)) + Fr(s * max(g), Q)
        anchor = (dl + Fr(1, 2) + dlta_lo - Fr(1, 32)) // 1
        bias = s * cword * F - ac * Q
        phase = (dl + Fr(1, 2) - anchor) * Q + bias
        phase_hi = (dh + Fr(1, 2) - anchor) * Q + bias
        hi = round((phase - s) / 65536)
        assert hi == round((phase_hi - s) / 65536)
        pack = hi * 65536 + s
        p0 = Fr(pack - bias, Q)
        if not (0 <= p0 + dlta_lo and p0 + dlta_hi < (1 << 32) // Q):
            misses[j] = "modulus reconstruction range"
            row.append((0, 0))
            continue
        # Worst slope/phase errors for this row, then residual warp error.
        eps_s = max(abs(Fr(s * F, Q) - d / H) for d in (dl, dh))
        eps_p = max(abs(p0 - (d + Fr(1, 2) - anchor)) for d in (dl, dh))
        err = eps_s * (Fr(ROW // 2) + Fr(max(g), F)) + (dh / H) * werr + eps_p
        assert err < GUARD, (j, float(err))
        max_error = max(max_error, err)
        base = ((126 + e) << 23) + anchor + ac
        row.append((pack & MASK, base & MASK))

    tables = """static const uint8_t pp_warp[512] = {
%s
};
static const struct { uint32_t pack, base; } pp_row[1024] = {
%s
};""" % (
        "\n".join("    " + ",".join(f"{v:2}" for v in g[i:i + 16]) + ","
                  for i in range(0, len(g), 16)),
        "\n".join(f"    {{0x{p:08x}u, 0x{b:08x}u}}," for p, b in row),
    )
    src = (DIR / "probe.in.c").read_text(encoding="ascii").replace("@TABLES@", tables)
    (DIR / "packed_exp.c").write_bytes(src.encode("ascii"))
    receipt = {
        "domain": ["bf800000", "bfffffff"],
        "miss": 0,
        "rows": ROWS,
        "disabled_rows": {str(k): v for k, v in misses.items()},
        "min_guard_ulp": str(GUARD),
        "maximum_proven_error_ulp": float(max_error),
        "maximum_proven_error_ulp_exact": str(max_error),
        "warp_operand_error_words_exact": str(werr),
        "table_bytes": len(g) + 8 * len(row),
        "packed_exp_c_sha256": hashlib.sha256(src.encode("ascii")).hexdigest(),
    }
    (DIR / "generate.json").write_bytes((json.dumps(receipt, indent=2) + "\n").encode("ascii"))
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    generate()
