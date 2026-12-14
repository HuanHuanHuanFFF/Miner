/* Quadratic minimax reduction of the cubic, with cross-binade cells excluded. */
static uint32_t eik_r02_exp_cell(uint32_t word)
{
    uint32_t offset = word - 0xbf800000u;
    if (offset >= 0x01000000u)
        return 0;

    const struct eik_r02_exp_row *row = &eik_r02_exp_rows[offset >> 15];
    uint32_t packed_slope = row->slope;
    if (packed_slope == 0)
        return 0;

    uint32_t t = offset & 0x7fffu;
    uint32_t slope = (packed_slope & 0x01ffffffu) - ((row->curve * t) >> 15);
    uint32_t delta = (slope >> 15) * t + (((slope & 0x7fffu) * t) >> 15);

    /* Throw out the interval within 14 Q31 units of a rounding midpoint. */
    uint32_t fraction_with_rounding = row->value - delta + 128u;
    if (((fraction_with_rounding + 14u) & 255u) <= 28u)
        return 0;
    return ((packed_slope >> 25) << 23) + (fraction_with_rounding >> 8);
}
