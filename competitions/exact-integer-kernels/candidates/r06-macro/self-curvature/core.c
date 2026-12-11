struct jet { uint32_t H, C0; int32_t A; };
/* TABLE */

static uint32_t project(uint32_t z, uint32_t i)
{
    const struct jet *r = table + i;
    int32_t t = (int32_t)(z & 16383u) - 8192;
    int32_t a = r->A;
    int32_t step = a * t;
    int32_t v = step >> 14;
    uint32_t p = r->C0 + (uint32_t)step + (uint32_t)((v * t) >> 10);
    if (!(p & 0x1c000u)) return 0;
    return r->H + (p >> 17);
}

uint32_t positive(uint32_t w)
{
    if ((w >> 23) != 127u) return 0;
    return project(w, (w << 9) >> 23);
}

uint32_t paired(uint32_t w)
{
    /* The folded key alone would alias words outside this binade. */
    if (((w << 1) >> 24) != 127u) return 0;
    uint32_t z = (w ^ (0u - (w >> 31))) - 0x3f800000u;
    return project(z, z >> 14);
}
