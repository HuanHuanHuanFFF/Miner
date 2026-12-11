/* For absolute input biased exponents 115..119. Caller classifies once.
 * Decode the rounded deficit from the input word, not absolute y. */
static inline uint32_t eik_r05_wide_rank(uint32_t w, uint32_t exponent)
{
    uint32_t mantissa = (w & 0x7fffffu) | 0x800000u;
#if EIK_R05_WR_FIXED
    uint32_t b = 14u;
    uint32_t index = ((exponent - 115u) << 9) | ((mantissa >> 14) & 511u);
#else
    uint32_t b = 14u + 2u*(119u-exponent);
    uint32_t index = mantissa >> b;
#endif
    uint32_t entry = eik_r05_wr_table[index];
    uint32_t width = 1u << b;
    uint32_t r = mantissa & (width-1u);
    uint32_t adjust_lo = entry >> 24;
    uint32_t dec = ((entry & 0xffffffu) >> (b+1u)) + (r >= (entry & (2u*width-1u)));
    if ((r << 1) < adjust_lo) dec = adjust_lo - r;
    return w - dec;
}
