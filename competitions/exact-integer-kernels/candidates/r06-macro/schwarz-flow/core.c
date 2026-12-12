struct cell { uint32_t h,p; int32_t a,b,c; };
/* TABLE */
static int32_t high(int32_t x,int32_t y)
{
    return (int32_t)(((int64_t)x*y)>>32);
}
static uint32_t flow(uint32_t w,uint32_t f,uint32_t use_fold)
{
    uint32_t z=(w&0x7fffffffu)-0x3e800000u;
    if (z>=0x02000000u) return 0;
    uint32_t g=f==2u ? 4u : 2u*f+(w>>31);
    const struct cell *r=(use_fold ? fold : direct)+(g*64+(z>>19));
    int32_t t=(int32_t)((w<<13)^0x80000000u);
    int32_t m=high(t,r->a);
    int32_t v=high(t,r->b+high(t,r->c));
    int32_t s=m+high(m,v);
    uint32_t p=r->p+(uint32_t)s+(uint32_t)high(s,high(v,v));
    if (!(p&224u)) return 0;
    uint32_t y=r->h+(p>>8);
    return f==2u ? y|(w&0x80000000u) : y;
}
