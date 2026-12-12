struct entry { uint32_t C; int32_t U; };
/* TABLE */

uint32_t tangent(uint32_t w)
{
    uint32_t z=w-0x007fe000u;
    if (((z<<1)>>25)!=63u) return 0;
    const struct entry *r=bank+((z>>14)&1023u);
    int32_t t=(int32_t)(w<<18)>>18;
    uint32_t c=r->C;
    int32_t u=r->U+(int32_t)(c>>23)*t;
    uint32_t p=(c<<9)+(uint32_t)(u-(((u>>13)*t)>>10));
    if (!(p&480u)) return 1;
    return (z&0xff000000u)|(p>>9);
}
