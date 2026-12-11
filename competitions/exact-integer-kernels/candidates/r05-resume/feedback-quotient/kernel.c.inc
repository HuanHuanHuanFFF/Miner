/* One anchor supplies both the output base and the slope. The denominator
 * depends only on the input residual; no per-row slope or curvature table.
 * Research return values: 0 outside, 1 needs further rounding work. */
static inline uint32_t fq_exp(uint32_t w)
{
    uint32_t u = 0xbfffffffu - w;
    if (u >= 0x800000u) return 0;
    uint32_t row = fq_anchors[u >> FQ_BITS];
    if (!row) return 1;
    uint32_t t = u & ((1u << FQ_BITS) - 1u);
    uint32_t j = row >> FQ_PHASE;
    uint32_t m = (j & 0x7fffffu) | 0x800000u;
    uint32_t slope = (m + (1u << (22-FQ_D_BITS))) >> (23-FQ_D_BITS);
    uint32_t n = slope*t + ((row & ((1u << FQ_PHASE)-1u)) << (FQ_D_BITS-FQ_PHASE));
    uint32_t k = (t + (1u << (23-FQ_D_BITS))) >> (24-FQ_D_BITS);
#if FQ_DIV
    uint32_t d = (1u << FQ_D_BITS) - k;
    uint32_t steps = n / d;
    uint32_t phase = n % d;
#else
    /* Add one feedback term in the same fixed-point lattice:
     * N/D + floor(N/D)*k/D, with an explicit bound against N/(D-k). */
    uint32_t p = n + (n >> FQ_D_BITS)*k;
    uint32_t d = 1u << FQ_D_BITS;
    uint32_t steps = p >> FQ_D_BITS;
    uint32_t phase = p & ((1u << FQ_D_BITS)-1u);
#endif
    if (phase - FQ_GUARD >= d - 2u*FQ_GUARD) return 1;
    return 0x3e000000u + j + steps;
}
