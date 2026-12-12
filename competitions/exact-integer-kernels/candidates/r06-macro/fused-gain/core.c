struct cell { uint32_t b,a,d; };
/* TABLE */
static int32_t high(int32_t x,int32_t y,uint32_t split) {
    if (!split) return (int32_t)(((int64_t)x*y)>>32);
    int32_t a=x>>16,b=x&65535,c=y>>16,d=y&65535;
    int32_t p=a*d+(int32_t)(((uint32_t)b*(uint32_t)d)>>16);
    int32_t q=c*b+(p&65535);
    return a*c+(p>>16)+(q>>16);
}
uint32_t span(uint32_t w,uint32_t split){
    uint32_t z=w-0xbf000000u;
    if(z>>25) return 0;
    const struct cell *r=bank+(z>>16);
    int32_t x=(int32_t)(w<<10);
    int32_t l=(int32_t)(r->b-(r->b&255u)*z);
    int32_t a=(int32_t)(r->a+(uint32_t)high(x,l,split));
    uint32_t p=r->d+(uint32_t)high(x,a,split);
    if (!(p&30u)) return 1;
    return 0x39800000u+(p>>5);
}
