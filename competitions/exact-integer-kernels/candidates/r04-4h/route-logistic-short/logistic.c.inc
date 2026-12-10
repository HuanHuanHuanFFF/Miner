/* V=(sigmoid(x)-1/2)*2^25. 32-bit arithmetic is bounded by build.py.
 * Signed shifts here are arithmetic under the pinned GCC/Clang toolchains.
 */
static inline int32_t eik_r04_logistic_offset(uint32_t u, uint32_t base_phase, uint32_t slope_curve)
{
    int32_t t = (int32_t)(u & 16383u) - 8192;
    int32_t p = (int32_t)(slope_curve >> 14) * t;
    int32_t q = ((int32_t)(slope_curve & 16383u) * t >> 19) * t;
    return p - q + (int32_t)((base_phase & 255u) << 10);
}

static inline uint32_t eik_r04_sigmoid_fast(uint32_t w)
{
    uint32_t u = w - 0x3f900000u;
    if (u >= 0x01700000u) return 0;
    const struct eik_r04_logistic_row *row = &eik_r04_logistic_rows[u >> 14];
    uint32_t base = row->base_phase >> 8;
    int32_t o = eik_r04_logistic_offset(u, row->base_phase, row->slope_curve);
    o += (int32_t)(((base & 1u) + 1u) << 18);
    uint32_t phase = (uint32_t)o & 0x7ffffu;
    if (phase - EIK_R04_LOGISTIC_GUARD > 0x7ffffu - 2u * EIK_R04_LOGISTIC_GUARD) return 0;
    return 0x3f000000u + (base >> 1) + (uint32_t)(o >> 19);
}

static inline uint32_t eik_r04_tanh_fast(uint32_t w)
{
    uint32_t u = (w & 0x7fffffffu) - 0x3f100000u;
    if (u >= 0x01700000u) return 0;
    const struct eik_r04_logistic_row *row = &eik_r04_logistic_rows[u >> 14];
    uint32_t base = row->base_phase >> 8;
    int32_t o = eik_r04_logistic_offset(u, row->base_phase, row->slope_curve) + 131072;
    uint32_t phase = (uint32_t)o & 0x3ffffu;
    if (phase - EIK_R04_LOGISTIC_GUARD > 0x3ffffu - 2u * EIK_R04_LOGISTIC_GUARD) return 0;
    return ((w & 0x80000000u) | 0x3e800000u) + base + (uint32_t)(o >> 18);
}
