struct head { uint32_t B; int32_t L, C; int16_t A, D; };
struct tail { int16_t b, d, f; uint16_t M; };
/* BANK */

/* Mode and fn are compile-time choices in the companion probes.
   Zero is unambiguous on this domain; caller still has the original argument. */
static uint32_t jet(uint32_t w, uint32_t fn, uint32_t mode)
{
    uint32_t pos = (w & 0x7fffffffu) - 0x3f400000u;
    if (pos >= 0x400000u) return 0;
    uint32_t neg = w >> 31;
    uint32_t g = fn == 2 ? 4 : 2*fn + neg;
    uint32_t base = fn == 2 ? ((w & 0x80000000u) | 0x3e800000u)
        : neg ? 0x3e000000u : fn ? 0x3e800000u : 0x3f800000u;
    uint32_t i = (g << 6) + (pos >> 16);
    const struct head *h = heads+i;
    int32_t t = (int32_t)(w & 65535u) - 32768;
    int32_t n2 = h->C + h->D*t;
    int32_t n1 = h->L + (n2 >> 15)*t;
    int32_t n0 = (n1 >> 15)*t;
    uint32_t p = h->B + (uint32_t)(h->A*t) + (uint32_t)(n0 >> 15);
    if (((p+4u) & 255u) >= 8u) return base+(p >> 8);
    if (mode == 1) return 0;
    const struct tail *c = tails+i;
    int32_t r2 = (n2 & 32767) - 16384;
    int32_t r1 = (n1 & 32767) - 16384;
    int32_t z = c->d + ((c->f*t) >> 15);
    z = r2 + ((z*t) >> 15);
    z = r1 + ((z*t) >> 15);
    z = ((z*t) >> 15) + (n0 & 32767) + c->b + (int8_t)p*32768;
    uint32_t upper = base+((p+128u) >> 8);
    if ((uint32_t)(z+64) >= 128u) return upper-(z < 0);
    if (mode == 2) return 0;
    return upper-1u+(((c->M*(2u*w+1u)) >> 15) & 1u);
}
