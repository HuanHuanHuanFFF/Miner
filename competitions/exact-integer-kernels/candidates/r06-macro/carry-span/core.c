struct cell { uint32_t b,d; };
/* TABLE */
static uint32_t split_high(int32_t x,uint32_t y) {
    int32_t a=x>>16;
    uint32_t b=(uint32_t)x&65535u,c=y>>16,d=y&65535u;
    int32_t t=a*(int32_t)d+(int32_t)((b*d)>>16);
    uint32_t v=b*c+((uint32_t)t&65535u);
    return (uint32_t)(a*(int32_t)c)+(uint32_t)(t>>16)+(v>>16);
}
uint32_t span(uint32_t w,uint32_t split) {
    uint32_t z=0xc0ffffffu-w;
    if (z>>25) return 0;
    const struct cell *r=bank+(z>>13);
    int32_t L=(int32_t)(r->b+(r->b&1023u)*z);
    uint32_t u=z<<9;
    uint32_t p=r->d+(split?split_high(L,u):(uint32_t)(((int64_t)L*u)>>32));
    if (!(p&28u)) return 1;
    return 0x39800000u+(p>>5);
}
