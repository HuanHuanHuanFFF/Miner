/* Candidate uses arithmetic right shifts of signed int32_t, as specified by
 * the pinned GCC/Clang implementations. build.py bounds all signed arithmetic.
 * S stands for the slope in output words per input step, scaled by 2^16.
 * Reusing S*t forms the first two terms of exp(-x0)*(1-exp(-h*t)),
 * with h=2^(e-23), without a wide multiply or a second stored coefficient.
 */
static inline int32_t eik_r04_exp_offset(uint32_t u, uint32_t packed)
{
    int32_t t = (int32_t)(u & 16383u) - 8192;
    int32_t linear = (int32_t)(packed >> 14) * t;
    int32_t quad = (linear >> (24u - (u >> 23))) * t;
    return linear - quad + (int32_t)((packed & 16383u) << 2) + 32768;
}

static inline uint32_t eik_r04_quad_exp(uint32_t w)
{
    uint32_t u = w - 0xbf800000u;
    if (u >= 0x1000000u) return 0;
    const struct eik_r04_exp_row *row = &eik_r04_exp_rows[u >> 14];
    int32_t off = eik_r04_exp_offset(u, row->packed);
    uint32_t phase = (uint16_t)off;
    if (phase - EIK_R04_EXP_GUARD > 65535u - 2u * EIK_R04_EXP_GUARD) return 0;
    return row->upper - (uint32_t)(off >> 16);
}
