/* Bit-domain quadratic with a power-of-two curvature. A shifted integer
 * slope plus one fused product represents both fractional slope and curvature.
 * This prototype covers -4 < x <= -1 and defers cross-output-binade cells. */
static uint32_t eik_r03_fused_exp(uint32_t word)
{
    uint32_t offset = word - 0xbf800000u;
    if (offset >= 0x01000000u) return 0;
    uint32_t row = offset >> 12;
    uint32_t a = eik_r03_fused_a[row];
    if (a == 0) return 0;
    uint32_t meta = eik_r03_fused_meta[row];
    uint32_t e = offset >> 23;
    int32_t t = (int32_t)(offset & 4095u) - 2048;
    uint32_t high = a >= 0xc0000000u;
    uint32_t s = 16u - 2u*e - high;
    uint32_t k = (a >> 29) + ((a & 0x1fffffffu) >= 0x10000000u);
    int32_t delta = (int32_t)(a >> (7u+e+high)) - (int32_t)(k << (22u-e-high));
    int32_t u = t-delta;
    uint32_t product = (uint32_t)t * (uint32_t)u;
    uint32_t negative = (((uint32_t)(t^u)) >> 31) & (product != 0);
    int32_t curve = (int32_t)(product >> s) - (int32_t)(negative << (32u-s));
    uint32_t linear = ((uint32_t)t * k) << (6u+e);
    uint32_t mantissa = a-linear+(uint32_t)curve;
    uint32_t radius = meta >> 8;
    if (((mantissa+128u+radius) & 255u) <= 2u*radius) return 0;
    return (((meta & 255u)-1u) << 23) + (mantissa >> 8) + ((mantissa & 255u) > 128u);
}
