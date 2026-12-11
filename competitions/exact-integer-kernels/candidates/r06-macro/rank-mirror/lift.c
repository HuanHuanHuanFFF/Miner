/* TABLE */
static uint32_t improved(uint32_t w,uint32_t factor)
{
    uint32_t z=w-0xbf800000u;
    if (z>=0x800000u) return 0;
    uint32_t r=table[z>>16];
    if (!r) return 0;
    int32_t t=(int32_t)(w&65535u)-32768;
    uint32_t p;
    if (factor) {
        int32_t v=((t*(t-32))>>15)-512*t;
        p=r+(uint32_t)(((int64_t)v*(int64_t)(r|0x80000000u))>>32);
    } else {
        int32_t a=16384+(int32_t)((r>>17)&16383u);
        int32_t m=a*t;
        int32_t u=128*(int32_t)(r&131071u)+32*a-m;
        p=r-(uint32_t)((m+(((u>>16)*t)>>8))>>6);
    }
    if (!(p&224u)) return 0;
    return 0x3e000000u+(p>>8);
}
