/* Probe for exp, paired or positive only. 0 outside, 1 diagnostic cold handoff. */
struct cell { uint32_t h, c; };
/* TABLE */
static uint32_t cell_eval(uint32_t w, uint32_t z, uint32_t handoff) {
    const struct cell *r = rows+(z>>14);
    uint32_t h=r->h, c=r->c, b=c>>14;
    int32_t t=(int32_t)(z&16383u)-8192;
    int32_t a=(int32_t)((((h+32u)<<9)>>15)+131072u);
    int32_t step=a*t;
    int32_t prod=(step>>14)*t;
    uint32_t p=b+(uint32_t)step+(uint32_t)(prod>>10);
    if ((p&0x1c000u)==0u) {
        if (handoff) return 1u;
        int32_t eps=(int32_t)((h<<26)+((b-73728u)<<9))>>14;
        int32_t l=(eps*t+131072)>>18;
        int32_t q=(prod+(((step&16383)*t)>>14))>>10;
        int32_t v=(l*t+8388608)>>24;
        int32_t f=(((((q>>3)*t)>>14)*21845)+2097152)>>22;
        uint32_t tilt=((w*c)>>9)&16u;
        p=b-8184u+(uint32_t)step+(uint32_t)(l+q+v+f)-tilt;
    }
    return h+(uint32_t)((int32_t)p>>17);
}
uint32_t positive(uint32_t w) {
    if ((w>>23)!=127u) return 0u;
    return cell_eval(w,w-0x3f800000u+3560u,0u);
}
uint32_t paired(uint32_t w) {
    if (((w<<1)>>24)!=127u) return 0u;
    uint32_t z=(w>>31)?(0xbfffffffu-w+12824u+(513u<<14)):(w-0x3f800000u+3560u);
    return cell_eval(w,z,0u);
}
uint32_t heat(uint32_t w) {
    if ((w>>23)!=127u) return 0u;
    return cell_eval(w,w-0x3f800000u+3560u,1u);
}
