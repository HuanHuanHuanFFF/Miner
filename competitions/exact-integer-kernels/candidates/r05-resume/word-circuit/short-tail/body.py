"""No-expansion trial: central tanh via a rank-centered quadratic and two low MULs."""

from fractions import Fraction as F
import json
import math

from cert import HERE, H, val, digest, read_ref


LO = 0x3f800000
HI = 0x40000000
N = 128
Q = 1 << 17
R = 1 << 15
COEF_SHIFT = 19
SIGN = 1 << 31
MID_U = 1 << 23
# Centered cubic Chebyshev residue, 4th-order remainder, quantization.
# eps(D) and eps(int shift) each <=1/8 ULP. eps(B) <= 1/128.
ERR = math.ceil(Q*(F(1,36)+F(1,384)+F(1,8)+F(1,8)+F(1,128)+F(1,512)))


def tan_iv(w):
    x = 2*val(w)
    assert 2 <= x <= 4
    p = t = F(1)
    for j in range(1, 35):
        t *= x/j
        p += t
    h = p + t*x/35/(1-x/36)
    return (p-1)/(p+1), (h-1)/(h+1)


def rn_iv(low, high):
    a, b = math.floor(low+F(1,2)), math.floor(high+F(1,2))
    assert a == b
    return a


def get_rows():
    v2, culled = [], []
    for j in range(N):
        w = LO+j*2*R+R
        l, h = tan_iv(w)
        sl, sh = 1-h*h, 1-l*l
        # Y coordinate is 2**24*T-2**23 with respect to word 0x3f000000.
        # The linear term incorporates the minimax degree-1 approximation
        # of the omitted center-cubic, (3/4) h_radius**2 * z.
        v = rn_iv((l*2**24-MID_U+F(1,2))*256, (h*2**24-MID_U+F(1,2))*256)
        t3l, t3h = sl*(6*l*l-2), sh*(6*h*h-2)
        a = rn_iv((2*sl + t3l/2**18)*Q, (2*sh + t3h/2**18)*Q)
        b = rn_iv(l*sl*2**14, h*sh*2**14)
        assert 0 < v < 2**32 and 0 < a < (1 << 17) and 0 < b < (1 << 13)
        d = (a & 0xffff) - (a & 0x10000)
        max_correction = math.ceil(F(b*R, 1 << COEF_SHIFT)+F(1,2))
        headroom = (abs(d)+max_correction)*R + ((v & 255) << 9)
        if headroom >= SIGN:
            # Only applied if actual arithmetic could exceed the signed
            # accumulation envelope. Check exact finite integer endpoint
            # combinations on that row, so a harmless triangle bound is
            # not enough to kill the row.
            p_l = p_h = 0
            for f in range(-R, R):
                p = f*(d-((f*b+(1<<18))>>19)) + ((v & 255) << 9)
                p_l, p_h = min(p_l,p), max(p_h,p)
            if p_l < -SIGN or p_h >= SIGN:
                culled.append({"row":j, "first_word":f"{w-R:08x}",
                               "signed_accumulator_extrema":[p_l,p_h]})
                a = b = 0
        v2.append((v, (b<<17)|a))
    return v2, culled


def old_rows():
    src = read_ref("#50").read_bytes().decode("ascii")
    rows = src.split("static const struct t_ep t_eps[]={",1)[1].split("};",1)[0].splitlines()
    tbl = [tuple(int(c.removesuffix("u"), 0) for c in r.strip("{},").split(","))
           for r in rows if r]
    return tbl[384:512]


def make():
    rows, cut = get_rows()
    table = "\n".join(f"    {{0x{v:08x}u, 0x{ab:08x}u}}," for v, ab in rows)
    raw = f"""/* Seedless central-body probe. Out-of-domain -> 0; in-domain unresolved -> 1.
 * A 128-row replacement encoding for this isolated body, not an add-on to #50.
 */
struct st_body_row {{ uint32_t base_phase, slopes; }};
static const struct st_body_row st_body_rows[128] = {{
{table}
}};

uint32_t st_body(uint32_t w)
{{
    uint32_t off = (w & 0x7fffffffu) - 0x3f800000u;
    uint32_t j = off >> 16;
    if (j >= 128u) return 0u;
    struct st_body_row row = st_body_rows[j];
    uint32_t f = (off & 65535u) - 32768u;
    uint32_t s = row.slopes;
    if (s == 0u) return 1u;
    uint32_t a = (s & 65535u) - (s & 65536u);
    uint32_t b = s >> 17;
    uint32_t correction = ((f*b + 0x80040000u) >> 19) - 4096u;
    uint32_t u = 0x80000000u + ((row.base_phase & 255u) << 9) + f*(a-correction);
    if (((u - {ERR}u) & 0x1ffffu) >= {Q-2*ERR}u) return 1u;
    uint32_t high = ((w & 0x80000000u) | 0x3effc000u) + (row.base_phase >> 8);
    return high + (u >> 17) + (f & (0u - ((s >> 16) & 1u)));
}}
"""
    oldtab = "\n".join("    {" + ",".join(f"0x{x:08x}u" for x in r) + "}," for r in old_rows())
    old = f"""/* Typed extraction of the existing #50 Thumb central approximation.
 * Includes range and original midpoint gate, not the caller's fallback.
 */
struct st_old_row {{ uint32_t q,v,p,aux; }};
static const struct st_old_row st_old_rows[128] = {{
{oldtab}
}};

uint32_t st_old_body(uint32_t w)
{{
    uint32_t off = (w & 0x7fffffffu) - 0x3f800000u;
    uint32_t j = off >> 16;
    if (j >= 128u) return 0u;
    const struct st_old_row *r = &st_old_rows[j];
    uint32_t f = off & 65535u;
    uint32_t b = (r->p - ((uint8_t)r->q)*f) >> 15;
    uint32_t m = (r->q - b*f) >> 15;
    uint32_t y = r->v + ((uint16_t)r->p)*f + ((m*f)>>15);
    if ((y & 508u) == 0u) return 1u;
    return ((w & 0x80000000u) | 0x3f000000u) + (y >> 9);
}}
"""
    return raw, old, cut


def main():
    new, old, cut = make()
    (HERE/"body.c").write_text(new, encoding="ascii", newline="\n")
    (HERE/"body-legacy.c").write_text(old, encoding="ascii", newline="\n")
    m1, m3 = [math.erf(2/(math.sqrt(2)*s))-math.erf(1/(math.sqrt(2)*s)) for s in (1,3)]
    receipt = {
        "seed": None, "source_sha256":digest(new.encode("ascii")),
        "legacy_typed_probe_sha256":digest(old.encode("ascii")),
        "parent_sha256":digest(read_ref("#50").read_bytes()),
        "domain": "1 <= abs(x) < 2 for both signs",
        "grid": "full binade, 128 legacy 16-bit-residual cells",
        "new_reference_footprint": N*8, "old_reference_footprint": N*16,
        "norm_1_mass": m1, "norm_3_mass": m3, "public_mixture_80_norm_3_20_norm_1": .8*m3+.2*m1,
        "guard_threshold_Q17": ERR, "safe_residue_width": Q - 2*ERR,
        "error_ulp_strictly_below": ERR/Q, "row_rejections_for_signed_headroom": cut,
    }
    text = json.dumps(receipt, indent=2)+"\n"
    (HERE/"body-build.json").write_text(text, encoding="ascii", newline="\n")
    print(text, end="")


if __name__ == "__main__":
    main()
