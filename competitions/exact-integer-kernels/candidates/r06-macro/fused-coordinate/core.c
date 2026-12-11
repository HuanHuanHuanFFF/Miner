struct header { uint32_t gain, bias; };
struct coeff { uint32_t c0; int32_t c1,c2,c3; };
/* TABLE */

static int32_t hi(int32_t u,int32_t v)
{
    return (int32_t)(((int64_t)u*v)>>32);
}

static uint32_t poly(const struct coeff *q,int32_t t)
{
    return q->c0+(uint32_t)hi(t,q->c1+hi(t,q->c2+hi(t,q->c3)));
}

/* Stage 1: address and phase. Stage 2: unrounded value.
   Stage 3: guarded exit. Stage 4: diagnostic ignoring the rounding guard. */
uint32_t fused(uint32_t w,uint32_t f,uint32_t stage)
{
    uint32_t a = w & 0x7fffffffu;
    uint32_t off = a-0x3d000000u;
    if (off >= (f==2u ? 0x3800000u : 0x4000000u)) return 0;
    uint32_t p,v,base,s,sub = 0;
    if (f==0u) {
        uint32_t i = (off>>19) | ((w>>31)<<7);
        uint32_t u = he[i].gain;
        p = (uint32_t)(int16_t)u*w + he[i].bias;
        if (stage==1u) return p;
        v = poly(je+(p>>26),(int32_t)((p<<6)^0x80000000u));
        s = 8u;
        base = u & 0xffff0000u;
    } else {
        uint32_t z = a+(f==2u ? 0x800000u : 0u);
        uint32_t i = (z>>23)-122u;
        p = ha[i].gain*z + ha[i].bias;
        if (stage==1u) return p;
        uint32_t j = p>>24;
        uint32_t d = m[j];
        if (!d) return 0;
        v = poly(ja+j,(int32_t)((p<<8)^0x80000000u));
        if ((f==2u && j<35u) || (f==1u && (w>>31) && j>35u)) {
            uint32_t lo = 1u-(v>>31);
            base = (126u-d-lo)<<23;
            s = 8u-lo;
        } else if (j<35u) {
            base = 0x3f000000u;
            sub = w>>31;
            s = 8u+d-sub;
        } else {
            base = 0x3f800000u;
            s = 8u+d-f;
            sub = 1u;
        }
        if (f==2u) base |= w & 0x80000000u;
    }
    if (stage==2u) return v;
    uint32_t unit = 1u<<s;
    uint32_t h = v + (unit>>1);
    if (stage==3u && ((h+8u)&(unit-1u))<16u) return 0;
    uint32_t delta = ((v>>(s-1u))+1u)>>1;
    return sub ? base-delta : base+delta;
}

uint32_t closed(uint32_t w,uint32_t f)
{
    uint32_t y = fused(w,f,3);
    if (y) return y;
    return f==0 ? eik_exp(w) : f==1 ? eik_sigmoid(w) : eik_tanh(w);
}
