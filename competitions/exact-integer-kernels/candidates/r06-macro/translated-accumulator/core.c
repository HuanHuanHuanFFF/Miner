struct entry { uint32_t A,B,H; };
/* TABLE */

static uint32_t translate(uint32_t w,uint32_t both)
{
    uint32_t v=w-0xbf800000u;
    if (v>=(both ? 0x1000000u : 0x800000u)) return 0;
    if (both && v>=0x800000u) v=(v<<1)-0x800000u;
    const struct entry *r=bank+(v>>16);
    int32_t t=(int32_t)(v&65535u)-32768;
    int32_t u=(int32_t)(w*r->A+r->B);
    int32_t p=u-(((u>>16)*t)>>8);
    if (!(p&0x3800)) return 0;
    return r->H+(uint32_t)(p>>14);
}
