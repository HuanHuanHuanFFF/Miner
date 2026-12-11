/* Off-line witness scan, not a contestant or a run-time decoder. */
static int64_t second(const uint32_t *p, uint32_t i, uint32_t t)
{
    return (int64_t)p[i] - 2 * (int64_t)p[i+t] + (int64_t)p[i+2*t];
}

static uint32_t test(const uint32_t *a, const uint32_t *b,
                     uint32_t i, uint32_t t, uint32_t live)
{
    int64_t x = second(a,i,t), y = second(b,i,t);
    if (x-y <= -4 || x-y >= 4) live &= 2u;
    if (x+y <= -4 || x+y >= 4) live &= 1u;
    return live;
}

static uint32_t window(const uint32_t *a, const uint32_t *b, uint32_t n, uint32_t live)
{
    if (n < 3u) return live;
    uint32_t h = (n-1u)>>1;
    live = test(a,b,0u,h,live);
    if (live && h >= 2u) {
        h >>= 1;
        live = test(a,b,0u,h,live);
        if (live) live = test(a,b,n-1u-2u*h,h,live);
        if (live) live = test(a,b,(n-1u-2u*h)>>1,h,live);
    }
    return live;
}

uint32_t found_alignment(const uint32_t *a, const uint32_t *b,
                         const uint32_t *b_rev, uint32_t w)
{
    for (uint32_t dir=0; dir<2u; ++dir) {
        const uint32_t *p = dir ? b_rev : b;
        for (uint32_t s=0; s<w; ++s) {
            uint32_t t=w-s, live=3u;
            if (s <= t) {
                live=window(a,p+s,t,live);
                if (live && s) live=window(a+t,p,s,live);
            } else {
                live=window(a+t,p,s,live);
                if (live) live=window(a,p+s,t,live);
            }
            if (live) return 1u+(dir<<30)+(s<<2)+live;
        }
    }
    return 0u;
}
