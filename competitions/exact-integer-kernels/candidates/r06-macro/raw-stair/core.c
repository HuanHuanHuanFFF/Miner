struct pair { int32_t a; uint32_t b; };
/* TABLE */
static uint32_t field(uint32_t w,uint32_t g,uint32_t high,uint32_t split) {
    const struct pair *r = bank+129u*g+((w>>16)&127u);
    uint32_t b=r[0].b;
    if (!b) return 1;
    int32_t a=r[0].a;
    int32_t d=r[1].a-a;
    int32_t v;
    uint32_t p;
    if (split) {
        int32_t t=(uint16_t)w;
        int32_t m=t*(d>>16)+(int32_t)(((uint32_t)t*(uint16_t)d)>>16);
        v=a+(m>>1);
        p=b+(uint32_t)(t*(v>>16))+(((uint32_t)t*(uint16_t)v)>>16);
    } else {
        uint32_t u=w<<16;
        v=a+(int32_t)(((int64_t)d*(u>>1))>>32);
        p=b+(uint32_t)(((int64_t)v*u)>>32);
    }
    if (!(p&224u)) return 1;
    return high+(p>>8);
}
uint32_t raw_eval(uint32_t w,uint32_t f,uint32_t neg,uint32_t split) {
    if (neg ? ((w>>23)!=383u) : (((w<<1)>>24)!=127u)) return 0;
    if (f==2) return field(w,4,0x3f000000u|(w&0x80000000u),split);
    if (f==1) return field(w,2+(w>>31),(w>>31)?0x3dc00000u:0x3f000000u,split);
    return field(w,w>>31,(w>>31)?0x3e000000u:0x40000000u,split);
}
