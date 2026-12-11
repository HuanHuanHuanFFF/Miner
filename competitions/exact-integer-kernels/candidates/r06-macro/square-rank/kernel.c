/* The tables and constants prepended by design.py are purely analytic. */
static uint32_t sq_core(uint32_t w)
{
    uint32_t j = w - 0xbf800000u;
    if (j >= 8388608u)
        return 0u;
    const struct sq_row *s = &sq_rows[j >> 11];
    uint32_t r = (~j) & 2047u;
    uint32_t t = s->translate + r;
    uint32_t z = t * t + s->phase;
    if ((((z - 524288u) & 2097151u) >= 1048576u) || !s->rank)
        return 0u;
    return s->rank + r + (z >> 21);
}

static uint32_t digit_core(uint32_t w)
{
    uint32_t e = ((w >> 23) & 255u) - 124u;
    if (e >= 6u)
        return 0u;
    uint32_t x = ((w & 8388607u) | 8388608u) << (e + 3u);
    uint32_t n = (x > cuts[8]) ? 8u : 0u;
    if (x > cuts[n + 4u]) n += 4u;
    if (x > cuts[n + 2u]) n += 2u;
    if (x > cuts[n + 1u]) n += 1u;
    uint32_t k, z;
    if (w >> 31) {
        k = 126u - n;
        z = mod31[n + 1u] - (x << 2);
    } else {
        k = 127u + n;
        z = (x << 2) - mod31[n] - (n != 0u);
    }

    uint32_t y = 0x80000000u;
    for (uint32_t i = 1u; i <= 31u; ++i) {
        uint32_t c = log_digit[i - 1u];
        if (z >= c) {
            z -= c;
            y += y >> i;
        }
    }
    /* y is a downward mantissa enclosure; the exact mantissa < y+126. */
    uint32_t phase = (y + 128u) & 255u;
    if (phase >= 130u)
        return 0u;
    return (k << 23) + (((y >> 8) + (y >> 7 & 1u)) - 8388608u);
}

uint32_t sq_probe(uint32_t w) { return sq_core(w); }
uint32_t digit_probe(uint32_t w) { return digit_core(w); }

/* Host verification actually invokes the separately compiled fixed exact-c. */
uint32_t sq_entry(uint32_t w) { uint32_t y = sq_core(w); return y ? y : eik_exp(w); }
uint32_t digit_entry(uint32_t w) { uint32_t y = digit_core(w); return y ? y : eik_exp(w); }
