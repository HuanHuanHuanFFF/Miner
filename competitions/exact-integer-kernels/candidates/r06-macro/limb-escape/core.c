struct pair { uint32_t b,d; };
/* TABLE */

/* Markers: 0 outside, 1 declined. */
static uint32_t limb(uint32_t w, uint32_t f)
{
    uint32_t i = (w-0xbf804000u) >> 15;
    if (i>=255u) return 0;
    const struct pair *r=bank+255u*f+i;
    uint32_t b=r->b, step=(b&511u)*w;
    int32_t v=(int32_t)(f==2 ? b-step : b+step) >> 14;
    int32_t t=(int32_t)(w<<17) >> 17;
    int32_t m=(int32_t)((uint32_t)v*(uint32_t)t);
    uint32_t coarse=f==0 ? 0u-384u : f==1 ? 0u-320u : 128u;
    uint32_t p=r->d+coarse*w+(uint32_t)(m>>10);
    if (!(p&224u)) return 1;
    return (f==0 ? 0x3e000000u : f==1 ? 0x3dc00000u : 0xbf000000u)+(p>>8);
}

uint32_t exp_p(uint32_t w) { return limb(w,0); }
uint32_t sig_p(uint32_t w) { return limb(w,1); }
uint32_t tan_p(uint32_t w) { return limb(w,2); }
