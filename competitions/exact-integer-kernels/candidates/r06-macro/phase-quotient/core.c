struct cell { uint32_t b,d; };
/* TABLE */
static uint32_t split_high(uint32_t x,uint32_t y) {
    uint32_t a=x>>16,b=x&65535u,c=y>>16,d=y&65535u;
    uint32_t t=a*d+((b*d)>>16);
    uint32_t v=b*c+(t&65535u);
    return a*c+(t>>16)+(v>>16);
}
uint32_t raw_eval(uint32_t w,uint32_t f,uint32_t neg,uint32_t split) {
    if (neg ? ((w>>23)!=383u) : (((w<<1)>>24)!=127u)) return 0;
    uint32_t g=(f==2u)?4u:2u*f+(w>>31);
    const struct cell *r=bank+256u*g+((w>>15)&255u);
    uint32_t step=(r->b&511u)*(f==2u?(w&0x7fffffffu):w);
    uint32_t L=(g==0u)?r->b+step:r->b-step;
    uint32_t axis=((g==1u||g==3u)?~w:w)<<9;
    uint32_t p=r->d+(split?split_high(axis,L):(uint32_t)(((uint64_t)axis*L)>>32));
    if (!(p&224u)) return 1;
    uint32_t K=f==2u?(0x3f000000u|(w&0x80000000u)):
        f==1u?((w>>31)?0x3dc00000u:0x3f000000u):((w>>31)?0x3e000000u:0x40000000u);
    return K+(p>>8);
}
