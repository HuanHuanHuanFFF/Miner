/* Host diagnostic only. The pinned template is a separate translation unit. */
uint32_t one(uint32_t w, uint32_t f, uint32_t mode)
{
    return jet(w,f,mode);
}

uint32_t closed(uint32_t w, uint32_t f)
{
    uint32_t v = jet(w,f,3);
    return v ? v : f == 2 ? eik_tanh(w) : f ? eik_sigmoid(w) : eik_exp(w);
}

uint32_t span(uint32_t g, uint32_t *counts)
{
    uint32_t f = g >> 1, sign = g << 31;
    for (uint32_t x = 0x3f400000u; x < 0x3f800000u; ++x) {
        uint32_t w = x | sign;
        uint32_t y = f == 2 ? eik_tanh(w) : f ? eik_sigmoid(w) : eik_exp(w);
        uint32_t r = jet(w,f,3), q = jet(w,f,1);
        if (y != r || !r || (q && q != r)) return w;
        if (q) counts[0]++;
        else {
            uint32_t k = jet(w,f,2);
            if (k && k != r) return w;
            counts[k ? 1 : 2]++;
        }
    }
    return 0;
}
