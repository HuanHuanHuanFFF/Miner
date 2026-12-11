/*
 * Development probe: exp over 1/2 <= |x| < 8, dyadic tiles of width 1/128.
 * The build prepends the two generated const arrays. The header is forced in.
 * Zero is a miss, never an accepted exp result in this domain.
 */
uint32_t exp_triangle_probe(uint32_t w)
{
    const uint32_t mag = w & 0x7fffffffu;
    if (mag - 0x3f000000u >= 0x02000000u)
        return 0;

    const uint32_t a = ((mag & 0x7fffffu) | 0x800000u) << ((mag >> 23) - 126u);
    const uint32_t sign = 0u - (w >> 31);
    const uint32_t z = ((a ^ sign) - sign) + (1u << 27);
    const struct exp_triangle_row *row = exp_triangle_rows + (z >> 17);
    const uint32_t u = z & 0x1ffffu;
    const uint32_t v = u >> 2;
    const uint32_t t = (u << 7) + ((v * v) >> 14) + exp_triangle_cubic[u >> 10];

    const uint32_t base = row->word;
    const uint32_t m = (base & 0x7fffffu) | 0x800000u;
    const uint32_t mh = m >> 12, ml = m & 4095u;
    const uint32_t th = t >> 12, tl = t & 4095u;
    const uint32_t p = mh * th + ((mh * tl + ml * th) >> 12);
    const uint32_t r = p + row->phase + 64u;
    const uint32_t binade_limit = (0x1000000u - m) << 7;

    if (r >= binade_limit) {
        const uint32_t s = r - binade_limit + 64u;
        if ((s & 255u) > 242u)
            return 0;
        return ((base | 0x7fffffu) + 1u) + (s >> 8);
    }
    if ((r & 127u) > 114u)
        return 0;
    return base + (r >> 7);
}
