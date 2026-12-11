struct entry { uint32_t A,B,H; int32_t C; };
/* TABLE */

static uint32_t fork_eval(uint32_t w,uint32_t f)
{
    uint32_t q=(w&0x7fffffffu)-0x3e800000u;
    if (q>=0x1800000u) return 0;
    uint32_t g=f==2u ? 4u : 2u*f+(w>>31);
    const struct entry *r=bank+(192u*g+(q>>17));
    int32_t t=(int32_t)(w&131071u)-65536;
    uint32_t axis=f==2u ? w&0x7fffffffu : w;
    int32_t u=(int32_t)(r->A*axis+r->B);
    int32_t v=((u>>13)*t)>>15;
    int32_t n=(r->C+(int16_t)r->C*t)>>16;
    int32_t p=u+((v*n)>>10);
    if (!(p&0x700)) return 0;
    uint32_t y=r->H+(uint32_t)(p>>11);
    return f==2u ? y|(w&0x80000000u) : y;
}
