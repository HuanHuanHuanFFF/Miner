/* The packed exponent/quantized mantissa is also the additive output base.
 * There is no curvature table and no second row field. */
static inline uint32_t eik_r05_one_load_exp(uint32_t w)
{
    uint32_t u = w - 0xbf800000u;
    if (u >= 0x800000u) return 0;
    uint32_t row = eik_r05_one_load_data[u >> EIK_R05_ONE_LOAD_SHIFT];
    uint32_t meta = row >> 16;
    uint32_t p = (meta | 0x8000u) * (row - (u << 5));
    uint32_t f = p & 0xfffffu;
    if (f - EIK_R05_ONE_LOAD_GUARD > 0xfffffu - 2u * EIK_R05_ONE_LOAD_GUARD) return 0;
    return 0x3dfff800u + (meta << 8) + (p >> 20);
}
