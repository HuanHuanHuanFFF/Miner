/* Generated row layout: Q31 value, slope and biased exponent, quadratic and cubic. */
static uint32_t eik_r02_exp_cell(uint32_t word)
{
    uint32_t offset = word - 0xbf800000u;
    if (offset >= 0x01000000u)
        return 0;

    const struct eik_r02_exp_row *row = &eik_r02_exp_rows[offset >> 15];
    uint32_t t = offset & 0x7fffu;
    uint32_t packed_curve = row->curve;
    uint32_t quadratic = (packed_curve & 0x3ffffu) - (((packed_curve >> 18) * t) >> 15);
    uint32_t packed_slope = row->slope;
    uint32_t slope = (packed_slope & 0x01ffffffu) - ((quadratic * t) >> 15);
    uint32_t delta = (slope >> 15) * t + (((slope & 0x7fffu) * t) >> 15);
    uint32_t result = row->value - delta;

    /* Each omitted term and integer truncation contributes to the six-unit radius. */
    uint32_t exponent = packed_slope >> 25;
    uint32_t shift = 8;
    if (result < 0x80000006u) {
        if (result >= 0x7ffffffau)
            return 0;
        shift = 7;
        exponent -= 1;
    }

    uint32_t midpoint = 1u << (shift - 1);
    uint32_t low = result & ((1u << shift) - 1);
    if (low - (midpoint - 6u) <= 12u)
        return 0;
    return ((exponent - 1) << 23) + (result >> shift) + (low > midpoint);
}
