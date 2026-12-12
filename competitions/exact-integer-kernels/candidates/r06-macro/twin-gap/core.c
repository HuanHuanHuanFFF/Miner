struct pair { uint32_t b,c; };
/* TABLE */
static uint32_t twin(uint32_t w,uint32_t tan)
{
    uint32_t k=tan ? (w<<1)-0x7e1f0000u : w-0x3f8f8000u;
    if (k>=(tan ? 0x03e00000u : 0x01f00000u)) return 0;
    const struct pair *r=bank+(k>>(tan ? 17 : 16));
    uint32_t b=r->b;
    int32_t t=(int16_t)w;
    uint32_t l=(b>>3)&65504u;
    int32_t v=(int32_t)(b+l*(uint32_t)t)>>16;
    uint32_t p=r->c-(b&255u)*(uint32_t)t+(uint32_t)((v*t)>>15);
    if (tan) {
        if (!(p&192u)) return 1;
        return (0x3f800000u|(w&0x80000000u))-(p>>8);
    }
    if (!p || !((p+128u)&448u)) return 1;
    return 0x3f800000u-((p+128u)>>9);
}
