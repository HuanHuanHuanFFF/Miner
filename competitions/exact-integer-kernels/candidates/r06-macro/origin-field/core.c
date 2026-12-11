struct entry { uint32_t H; int32_t U,AC; };
/* TABLE */
static uint32_t field(uint32_t w, uint32_t tan)
{
    if (((w << 1) >> 24) != 127u) return 0;
    uint32_t idx = tan ? 256u+((w >> 16)&127u) : ((w ^ (w << 8)) >> 24);
    const struct entry *r = bank+idx;
    int32_t t = (int32_t)(w & 65535u) - 32768;
    int32_t v = r->U + (r->AC >> 16)*t;
    int32_t p = r->U + (int16_t)r->AC*t + (((v >> 16)*t) >> 8);
    if (!(p & 0x3800)) return 0;
    uint32_t y = r->H+(uint32_t)(p >> 14);
    return tan ? (y | (w & 0x80000000u)) : y;
}

uint32_t sig_probe(uint32_t w) { return field(w,0); }
uint32_t tan_probe(uint32_t w) { return field(w,1); }
