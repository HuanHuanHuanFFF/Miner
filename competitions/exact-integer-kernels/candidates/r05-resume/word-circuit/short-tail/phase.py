"""Second central shape: choose a phase anchor so the operand sign is known."""

from fractions import Fraction as F
import json
import math

from body import LO, R, N, Q, tan_iv, rn_iv
from cert import HERE, digest


SCALE = 17
RF = R + 15
DX = F(RF, 1 << 23)
TIMELESS = (2**24*F(2,3)*DX**3/24 + 2**24*16*DX**4/24 +
            F(RF, Q) + F(RF*RF, Q*(1 << SCALE)*2) + F(1,512))
PHASE_ERR = math.ceil(Q*TIMELESS)


def choices():
    data, anchors = [], []
    signed_span = 0
    for row in range(N):
        for j in range(16):
            l, h = tan_iv(LO+row*2*R+R+j)
            a, b = 1-h*h, 1-l*l
            v = rn_iv((l*2**24-2**23+F(1,2))*256, (h*2**24-2**23+F(1,2))*256)
            T3l, T3h = a*(6*l*l-2), b*(6*h*h-2)
            d = rn_iv((2*a + T3l*DX**2/4)*Q, (2*b + T3h*DX**2/4)*Q)
            c = rn_iv(l*a*2**12, h*b*2**12)
            assert 0 < d < Q and 0 < c < 2**11 and 0 < v < 2**32
            bias = (v & 255) << 9
            if bias >= d:
                continue
            rv = math.ceil(F(RF*c, 1 << SCALE)+F(1,2))
            assert d > rv and (d+rv)*RF + bias < 2**32
            signed_span = max(signed_span, (d+rv)*RF+bias)
            data.append((v, (j<<28)|(c<<17)|d))
            anchors.append(j)
            break
        else:
            raise ArithmeticError(f"no sign-safe rounding phase in row {row}")
    return data, anchors, signed_span


def make():
    data, anchors, span = choices()
    tab = "\n".join(f"    {{0x{v:08x}u, 0x{s:08x}u}}," for v, s in data)
    text = f"""/* No table growth: same 128-row shape, different phase placement.
 * f<0 => exact integer accumulator is negative, f>=0 => nonnegative.
 * Hence extract its low quotient and subtract sign(f)*32768 afterwards.
 */
struct st_body_row {{ uint32_t v,s; }};
static const struct st_body_row st_body_rows[128] = {{
{tab}
}};
uint32_t st_body(uint32_t w)
{{
    if (((w >> 23) & 255u) != 127u) return 0u;
    struct st_body_row row = st_body_rows[(w >> 16) & 127u];
    uint32_t f = (w & 65535u) - 32768u - (row.s >> 28);
    uint32_t correction = ((f*((row.s >> 17) & 2047u) + 0x80010000u) >> 17) - 16384u;
    uint32_t p = f*((row.s & 0x1ffffu) - correction) + ((row.v & 255u) << 9);
    if (((p - {PHASE_ERR}u) & 0x1ffffu) >= {Q-2*PHASE_ERR}u) return 1u;
    uint32_t base = (w & 0x80000000u) | 0x3f000000u;
    return base + (row.v >> 8) + (p >> 17) - ((f >> 31) << 15);
}}
"""
    return text, data, anchors, span


def main():
    text, _, anchors, span = make()
    (HERE/"body-phase.c").write_text(text, encoding="ascii", newline="\n")
    report = {
        "seed":None, "source_sha256":digest(text.encode("ascii")),
        "rows":N, "table_bytes":8*N, "phase_anchor_offset_by_row":anchors,
        "largest_certified_abs_numerator":span, "error_guard_Q17":PHASE_ERR,
        "error_ulp_strictly_below":PHASE_ERR/Q,
        "proof":"phase in [0,d) and correction <=0 when f<0. "
                "Numerator has sign of f without signed multiply or widened product.",
    }
    d = json.dumps(report,indent=2)+"\n"
    (HERE/"body-phase-build.json").write_text(d, encoding="ascii", newline="\n")
    print(json.dumps({k:v for k,v in report.items() if k != "phase_anchor_offset_by_row"},indent=2))


if __name__ == "__main__":
    main()
