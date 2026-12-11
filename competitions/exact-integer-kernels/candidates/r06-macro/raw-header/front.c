/*
 * Input-to-output chart projection. Diagnostic only: mantissa is supplied
 * exactly in [2^23, 2^24] at the output's true exponent. Zero marks a miss.
 * make.py prepends the fixed const tables; integer types are forced in.
 */
uint32_t raw_head_exp(uint32_t w, uint32_t mantissa)
{
    uint32_t d = (w & 0x7fffffffu) - 0x3d000000u;
    if (d >= 0x04800000u)
        return 0u;
    uint32_t sign = w >> 31;
    uint32_t v = w ^ (0u - sign);
    uint32_t row = raw_exp_rows[(d >> 19) + 144u * sign];
    return (((v << 4) + row) & 0xff800000u) + mantissa;
}

uint32_t raw_head_sigmoid(uint32_t w, uint32_t mantissa)
{
    uint32_t d = (w & 0x7fffffffu) - 0x3d000000u;
    if (d >= 0x04800000u)
        return 0u;
    if (!(w >> 31))
        return 0x3e800000u + mantissa;
    uint32_t row = raw_sigmoid_rows[d >> 19];
    return ((((~w) << 4) + row) & 0xff800000u) + mantissa;
}

uint32_t raw_head_tanh(uint32_t w, uint32_t mantissa)
{
    uint32_t d = (w & 0x7fffffffu) - 0x3d000000u;
    if (d >= 0x04800000u)
        return 0u;
    uint32_t row = raw_tanh_rows[d >> 19];
    uint32_t z = (((w << 4) + row) & 0xff800000u) + mantissa;
    return z | (w & 0x80000000u);
}
