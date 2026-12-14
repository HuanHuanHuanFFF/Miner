/* A direct input-bit cell with an always-nonnegative fused quadratic product.
 * The row stores a minimax-adjusted constant and a ceiling-coded slope.
 * Two 32-bit products; no input conversion, sign recovery or normalization. */
static uint32_t eik_r03_fused_unsigned(uint32_t word)
{
    uint32_t offset = word - 0xbf800000u;
    if (offset >= 0x01000000u) return 0;
    uint32_t row = offset >> 12;
    uint32_t a = eik_r03_fu_a[row];
    if (a == 0) return 0;
    uint32_t p = eik_r03_fu_p[row];
    uint32_t t = offset & 4095u;
    uint32_t s = 13u + ((p >> 25) & 3u);
    uint32_t k = 16u + ((p >> 20) & 31u);
    uint32_t linear = (t*k) << (4u+(s<15u));
    uint32_t curve = (t*(t+(p & 0xfffffu))) >> s;
    uint32_t mantissa = a-linear+curve;
    uint32_t radius = 9u << (p >> 30);
    if (((mantissa+128u+radius)&255u) <= 2u*radius) return 0;
    return ((120u+((p >> 27)&7u)) << 23) + (mantissa >> 8) + ((mantissa&255u)>128u);
}
