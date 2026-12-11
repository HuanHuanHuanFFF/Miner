/* If the initial rounding interval straddles a midpoint, extend the same
 * fixed-point estimate rather than starting a separate exp algorithm. */
static inline uint32_t eik_r05_one_load_exp(uint32_t w)
{
    uint32_t u = w - 0xbf800000u;
    if (u >= 0x800000u) return 0;
    uint32_t index = u >> EIK_R05_ONE_LOAD_SHIFT;
    uint32_t row = eik_r05_one_load_data[index];
    uint32_t meta = row >> 16;
    uint32_t s = meta | 0x8000u;
    uint32_t p = s * (row - (u << 5));
    uint32_t f = p & 0xfffffu;
    if (f - EIK_R05_ONE_LOAD_GUARD > 0xfffffu - 2u * EIK_R05_ONE_LOAD_GUARD) {
        uint32_t corr = eik_r05_refine_data[index];
        if (!corr) return 0;
        int32_t r = 1024 - (int32_t)(u & 2047u);
        int32_t d0 = ((int32_t)(corr & 255u) - 128) * 1024;
        int32_t d1 = ((int32_t)(corr >> 8) - 128) * r;
        uint32_t quad = (((uint32_t)(r*r) >> 4) * s) >> 15;
        p += (uint32_t)(d0 + d1 + (int32_t)quad);
        f = p & 0xfffffu;
        if (f - 1100u > 0xfffffu - 2200u) return 0;
    }
    return 0x3dfff800u + (meta << 8) + (p >> 20);
}
