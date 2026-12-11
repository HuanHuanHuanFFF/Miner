struct cell { uint32_t h,b; };
/* TABLE */

static uint32_t project(uint32_t w, uint32_t tan)
{
    if (((w << 1) >> 24) != 127u) return 0;
    uint32_t index = tan ? 1024u+((w << 9) >> 23) : ((w ^ (w << 8)) >> 22);
    uint32_t h = bank[index].h, b = bank[index].b;
    int32_t t = (int32_t)(w & 16383u) - 8192;
    int32_t a = (int32_t)(h << 13) >> 13;
    int32_t d = ((int8_t)b * t) >> (tan ? 12 : 13);
    uint32_t p = b + (uint32_t)(t * (a+d));
    if (!(p & (tan ? 0x38000u : 0x18000u))) return 0;
    if (tan)
        return (0x3f000000u + (h >> 9) + (p >> 18)) | (w & 0x80000000u);
    return 0x3df00000u + (h >> 7) + (p >> 17);
}

uint32_t sig_probe(uint32_t w) { return project(w,0); }
uint32_t tan_probe(uint32_t w) { return project(w,1); }
