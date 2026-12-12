struct cell { uint32_t b; int32_t d; };
/* TABLE */
static uint32_t high_u(uint32_t x,uint32_t y) {
    uint32_t a=x>>16,b=x&65535u,c=y>>16,d=y&65535u;
    uint32_t t=a*d+((b*d)>>16);
    uint32_t u=b*c+(t&65535u);
    return a*c+(t>>16)+(u>>16);
}
static uint32_t hi(uint32_t x,uint32_t y,uint32_t split) {
    return split?high_u(x,y):(uint32_t)(((uint64_t)x*y)>>32);
}
uint32_t span(uint32_t w,uint32_t split) {
    uint32_t z=w-0xbf000000u;
    if(z>>25) return 0;
    uint32_t x=((w&8388607u)|8388608u)<<((z>>23)+5);
    uint32_t p=~hi(x,3098164009u,split);
    uint32_t nib=(~(x*3098164009u))>>28;
    const struct cell *r=bank+((p>>19)&511u);
    uint32_t t=(p<<13)^0x80000000u;
    int32_t v=((int32_t)r->b>>9)+(((int32_t)(r->b&511u)*((int32_t)t>>13))>>15);
    uint32_t q;
    if(split) q=high_u(t,(uint32_t)v)-(t&(uint32_t)(v>>31))-((uint32_t)v&(0u-(t>>31)));
    else q=(uint32_t)(((int64_t)(int32_t)t*v)>>32);
    uint32_t h=p+(uint32_t)((int32_t)((uint32_t)r->d+q+nib)>>4);
    if (!(h&30u)) return 1;
    return 0x37800000u+(h>>5);
}
