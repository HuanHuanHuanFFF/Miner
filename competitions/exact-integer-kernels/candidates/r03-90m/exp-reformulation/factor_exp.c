/* Factorization exp(k/128 + j/32768 + r/2^27).
 * Tables represent the first two factors, removing multiplication by log2(e).
 * Input restriction guarantees the Q27 conversion is exact and fits int32_t.
 * Return zero only as a fallback sentinel (all covered outputs are positive).
 */
static uint32_t eik_r03_factor_exp(uint32_t word)
{
    uint32_t magnitude = word & 0x7fffffffu;
    if (magnitude - 0x3d800000u >= 0x03800000u)
        return 0;
    uint32_t raw = ((magnitude & 0x7fffffu) | 0x800000u)
                   << ((magnitude >> 23) - 123u);
    int32_t q = (word >> 31) ? -(int32_t)raw : (int32_t)raw;
    uint32_t coarse = (uint32_t)((q >> 20) + 1024);
    uint32_t fine = ((uint32_t)q >> 12) & 255u;
    uint32_t residual = (uint32_t)q & 4095u;
    uint32_t a = eik_r03_factor_a[coarse];
    uint32_t b = eik_r03_factor_b[fine];
    uint32_t delta = b - 0x80000000u;
    uint32_t c = b + (residual << 4) + (((delta >> 12) * residual) >> 15);
    uint64_t product = (uint64_t)a * c;
    uint32_t carry = (uint32_t)(product >> 63);
    uint32_t mantissa = (uint32_t)(product >> (31u + carry));
    uint32_t bias = eik_r03_factor_bias[coarse] + carry;
    /* A conservative eight-Q31-unit interval. Its proof is in PROOF.md. */
    if (((mantissa + 136u) & 255u) <= 16u)
        return 0;
    return ((bias - 1u) << 23) + (mantissa >> 8) + ((mantissa & 255u) > 128u);
}
