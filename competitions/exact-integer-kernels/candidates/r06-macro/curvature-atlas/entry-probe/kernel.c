/* Generated tables are prepended by synth.py; the fixed kit supplies types. */

static uint32_t atlas_core(uint32_t w)
{
    uint32_t e = ((w >> 23) & 255u) - 124u;
    if (e >= 6u)
        return 0u;

    uint32_t sign = w >> 31;
    uint32_t q = ((w & 8388607u) | 8388608u) << e;
    uint32_t oq = q ^ (0u - sign);
    uint32_t b = (q >> 18) | (sign << 11);
    uint32_t k = (directory[b] + (oq & 262143u)) >> 18;
    const struct tile *r = &tiles[k];
    uint32_t ctl = r->ctrl;
    if (ctl == 0u)
        return 0u;

    uint32_t u = (oq - r->origin) >> e;
    uint32_t c = r->slope;
    /* Q26 slope, Q8 result: exact round-half-up of the quantized product. */
    uint32_t a = (u * (c >> 13) + ((u * (c & 8191u)) >> 13) + 16u) >> 5;

    /* Only the shared curve is evaluated in the reduced Q16 coordinate. */
    uint32_t p = (u >> ((ctl >> 19) & 3u)) * (ctl & 524287u);
    uint32_t t = ((p >> 15) + 1u) >> 1;
    uint32_t bowl = (t * (65536u - t) + 32768u) >> 16;

    uint32_t z = r->base + a - bowl + cubic[t >> 10];
    /* z includes 1/2 ULP; distance to a true RNE boundary must be >= 8 ticks. */
    if (((z - 8u) & 255u) > 240u)
        return 0u;
    return (ctl & 0x7f800000u) + (z >> 8);
}

uint32_t atlas_probe(uint32_t w)
{
    return atlas_core(w); /* 0 is never an accepted output in the atlas. */
}

/* Exercise an actual fallback with the separately compiled fixed exact-c. */
uint32_t atlas_entry(uint32_t w)
{
    uint32_t v = atlas_core(w);
    return v ? v : eik_exp(w);
}
