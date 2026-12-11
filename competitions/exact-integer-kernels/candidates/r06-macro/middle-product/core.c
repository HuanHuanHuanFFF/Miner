struct four { uint32_t h,b; int32_t l,c; };
struct three { uint32_t b; int32_t l,c; };
/* TABLE */

static uint32_t near(uint32_t w,uint32_t f,uint32_t compact)
{
    if (((w<<1)>>24)!=127u) return 0;
    uint32_t i=(w^(w<<8))>>24;
    uint32_t h,b;
    int32_t l,c,a;
    if (!compact) {
        const struct four *p=r0+256*f+i;
        h=p->h;
        b=p->b;
        l=p->l;
        c=p->c;
        a=(int16_t)h;
    } else {
        const struct three *p=r1+256*f+(f==2u ? ((w>>16)&127u) : i);
        b=p->b;
        l=p->l;
        c=p->c;
        a=(int16_t)c;
        h=f==2u ? (w&0x80000000u)|0x3f000000u :
          (f==0u ? 0x40000000u-((w&0x80000000u)>>6) :
           (w>>31) ? 0x3d900000u : 0x3f000000u);
    }
    int32_t t=(int32_t)(w&65535u)-32768;
    int32_t m=a*t;
    int32_t s=(c+(f==0u ? (m>>4) : f==1u ? 0 : (m>>3)))>>15;
    int32_t r=(l+s*t)>>15;
    uint32_t y=b+(uint32_t)m+(uint32_t)((r*t)>>15);
    if (!(y&240u)) return 0;
    return h+(y>>8);
}
