struct line { int32_t ac,u; };
/* TABLE */

uint32_t tangent(uint32_t w)
{
    uint32_t z=(w<<1)-0x77ff0000u;
    if (z>=0x04000000u) return 0;
    const struct line *r=bank+(z>>17);
    int32_t t=(int16_t)w;
    int32_t a=r->ac;
    int32_t u=r->u+(int16_t)a*t;
    int32_t p=u+(((u>>16)*t)>>7);
    if (!(p&0x7e00)) return 1;
    return w+(uint32_t)(a>>16)+(uint32_t)(p>>15);
}
