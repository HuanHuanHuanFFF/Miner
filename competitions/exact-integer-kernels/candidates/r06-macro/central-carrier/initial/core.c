struct entry { uint32_t C; int32_t U; };
/* TABLE */

uint32_t tangent(uint32_t w)
{
    uint32_t z=(w<<1)-0x7effc000u;
    if (z>=0x02000000u) return 0;
    const struct entry *r=bank+(z>>15);
    int32_t t=(int32_t)(w<<18)>>18;
    uint32_t c=r->C;
    int32_t u=r->U+(int32_t)(c&511u)*t;
    uint32_t p=c+(uint32_t)(u-(((u>>13)*t)>>10));
    if (!(p&480u)) return 1;
    return (w&0x80000000u)|0x3f000000u|(p>>9);
}
