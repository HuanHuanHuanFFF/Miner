struct cell { uint32_t H,C0; int32_t C1,C2; };
/* TABLE */
static int32_t split_j(int32_t t,int32_t c)
{
    return ((t*(c>>14))>>4) + ((t*(c&16383))>>18);
}
static int32_t full_j(int32_t a,int32_t b)
{
    return (int32_t)(((int64_t)a*b)>>32);
}
static uint32_t payload(uint32_t w,uint32_t f,uint32_t short_path)
{
    if (((w<<1)>>24)!=127u) return 0;
    const struct cell *r = rows+((f<<6)+((w^(w<<8))>>26));
    int32_t u = (int32_t)((w<<14)^0x80000000u);
    int32_t c = (int16_t)r->H, v2,v1;
    uint32_t p;
    if (short_path) {
        int32_t t = u>>14;
        v2 = r->C2 + ((c*(t>>3))>>15);
        v1 = r->C1 + split_j(t,v2);
        p = r->C0 + (uint32_t)split_j(t,v1);
    } else {
        v2 = r->C2 + full_j(u,c);
        v1 = r->C1 + full_j(u,v2);
        p = r->C0 + (uint32_t)full_j(u,v1);
    }
    if (!(p&240u)) return 0;
    return r->H+(p>>8);
}
