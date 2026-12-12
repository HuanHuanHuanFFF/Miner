struct cell { uint32_t A,B,H; };
/* TABLE */
static uint32_t hybrid(uint32_t w)
{
    uint32_t q=(0xc07fffffu-w)>>23;
    if (q>=7u) return 0;
    uint32_t x=((w<<8)|0x80000000u)>>(7+q);
    const struct cell *r=bank+(x>>16);
    int32_t t=(int32_t)(x&65535u)-32768;
    int32_t u=(int32_t)(w*r->A+r->B);
    int32_t p=u-(((u>>16)*t)>>8);
    if (!(p&0x3800)) return 0;
    return r->H+(uint32_t)(p>>14);
}
