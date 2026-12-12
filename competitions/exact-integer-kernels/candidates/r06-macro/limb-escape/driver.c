/* Independent centered int64 evaluation, marker counts for every natural word. */
uint32_t population(uint32_t *out)
{
    const int32_t slope[3] = {-384,-320,128};
    const uint32_t offset[3] = {0x3e000000u,0x3dc00000u,0xbf000000u};
    for (uint32_t f=0; f<3; ++f) {
        for (uint32_t n=0; n<8388608; ++n) {
            uint32_t w=0xbf800000u+n;
            uint32_t actual=limb(w,f), expected=0;
            uint32_t j=(n+16384u)/32768u;
            if (j && j<256u) {
                const struct pair *r=bank+255u*f+j-1;
                int64_t t=(int64_t)n-32768*j;
                int64_t a=(int64_t)(r->b % 512u)*(f==2 ? -1 : 1);
                int64_t center=(int32_t)(r->b+a*(0xbf800000u+32768u*j));
                int64_t step=(center+a*t)>>14;
                if (r->d==0 && !(r->b&511u)) {
                    expected=1;
                } else {
                    int64_t z=r->d+(int64_t)slope[f]*w+((step*t)>>10);
                    uint32_t p=(uint32_t)z;
                    expected=p%256u<32u ? 1 : offset[f]+p/256u;
                }
            }
            if (expected!=actual) return w;
            ++out[3*(64*f+n/131072u)+(actual<2u ? actual : 2u)];
        }
    }
    return 0;
}

uint32_t handoff(uint32_t w,uint32_t f)
{
    uint32_t y=limb(w,f);
    return y>=2u ? y : f==0 ? eik_exp(w) : f==1 ? eik_sigmoid(w) : eik_tanh(w);
}
