/* Generated table `anchor` is prepended by run.py. Three test entry points,
   not competition source. 0 = outside; 1 = ambiguity; m signed binades only. */
static uint32_t field(uint32_t w, uint32_t mode) {
    uint32_t k = ((w>>23)&255u)-122u;
    if (k>=9u) return 0;
    uint32_t m = (w&8388607u)|8388608u;
    uint32_t x = m<<k;
    uint32_t q;
    if (mode==0u)
        q = (m<<8)/(363409u<<(8u-k));
    else if (mode==1u) {
        uint32_t t = ((x>>16)*47274u)>>18;
        q = t+(x-363409u*t>=363409u);
    } else
        q = ((x>>16)*47275u)>>18;
    uint32_t neg = 0u-(w>>31);
    uint32_t h = q^neg;
    uint32_t a = anchor[h&511u];
    uint32_t r0 = (x<<13)-2977044472u*q-1488522236u;
    uint32_t r = (uint32_t)((int32_t)(((r0^neg)-neg)+512u)>>10);
    uint32_t v = (uint32_t)((int32_t)r>>5);
    uint32_t z = r+((v*v+2097152u)>>22);
    uint32_t g = (a+1024u)>>11;
    uint32_t u = g*(uint32_t)((int32_t)z>>11)+((g*(z&2047u))>>11);
    uint32_t d = (uint32_t)((int32_t)(u+256u)>>9);
    uint32_t p = a+d+118u;
    if (p<0x80000080u || (p&255u)>235u) return 1;
    return ((126u+(uint32_t)((int32_t)h>>9))<<23)+(p>>8);
}
uint32_t direct(uint32_t w) { return field(w,0u); }
uint32_t fixed(uint32_t w)  { return field(w,1u); }
uint32_t nearby(uint32_t w) { return field(w,2u); }
