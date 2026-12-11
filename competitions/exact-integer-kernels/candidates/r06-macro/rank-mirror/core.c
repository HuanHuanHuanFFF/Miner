/* TABLE */
static uint32_t mirror(uint32_t w)
{
    uint32_t z=w-0xbf800000u;
    if (z>=0x800000u) return 0;
    uint32_t r=table[z>>16];
    if (!r) return 0;
    int32_t a=256+(int32_t)((r>>23)&255u);
    int32_t t=(int32_t)(w&65535u)-32768;
    int32_t m=a*t;
    int32_t u=2*(int32_t)(r&8388607u)+32*a-m;
    uint32_t p=r-(uint32_t)m-(uint32_t)(((u>>10)*t)>>14);
    if (!(p&224u)) return 0;
    return 0x3e000000u+(p>>8);
}
