struct cell { uint32_t h,b; };
/* TABLE */

static uint32_t step(uint32_t w,uint32_t axis)
{
    uint32_t z=w-0xbf800000u;
    if (z>=(axis ? 0x1000000u : 0x800000u)) return 0;
    if (axis && z>=0x800000u) z=(z<<1)-0x800000u;
    const struct cell *r=bank+(z>>16);
    int32_t t=(int32_t)(z&65535u)-32768;
    int32_t m=(int16_t)r->h*t;
    int32_t n=((int32_t)(uint8_t)r->b-(m>>16))*t;
    uint32_t p=r->b+(uint32_t)m+(uint32_t)(n>>8);
    if (!(p&0x3800u)) return 0;
    return r->h+(p>>14);
}
