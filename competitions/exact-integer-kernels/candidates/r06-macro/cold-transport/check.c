struct patch { int16_t a,b,c,d,cut; uint16_t width; };
/* PATCH */
/* control only: classify a frozen domain, 0=outside, 1=unresolved */
uint32_t finish(uint32_t w) {
    uint32_t z=w-0xbf000000u;
    if(z>>25) return 0;
    const struct cell *r=bank+(z>>16);
    int32_t x=(int32_t)(w<<10);
    int32_t l=(int32_t)(r->b-(r->b&255u)*z);
    int32_t a=(int32_t)(r->a+(uint32_t)high(x,l,0));
    uint32_t p=r->d+(uint32_t)high(x,a,0);
    uint32_t guess=0x39800000u+(p>>5);
    if (p&30u) return guess;
    if (!p) return 1u;
    /* Recover the discarded outer fraction and transport the inner fraction. */
    int32_t f=(int32_t)((uint32_t)x*(uint32_t)l ^ 0x80000000u);
    int32_t d=(int32_t)((uint32_t)x*(uint32_t)a>>18)+(high(x,f,0)>>18)
                 +((int32_t)(p&1u)-1)*16384;
    int32_t t=(int32_t)(uint16_t)w-32768;
    const struct patch *q=cor+(z>>16);
    int32_t v=q->d;
    v=q->c+((v*t)>>15);
    v=q->b+((v*t)>>15);
    v=q->a+((v*t)>>15);
    int32_t e=d+((v*t)>>15);
    int32_t s=e-q->cut;
    if ((uint32_t)s<q->width) return 1u;
    return guess-(uint32_t)(s<0);
}
