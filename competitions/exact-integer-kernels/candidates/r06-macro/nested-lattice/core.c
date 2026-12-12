struct tuple { uint32_t P; int32_t A,B; };
/* TABLE */
static int32_t mulh(int32_t a,int32_t b)
{
    return (int32_t)(((int64_t)a*b)>>32);
}
static int32_t short_high(int32_t t,int32_t a,uint32_t r)
{
    /* t is the raw signed phase. Return floor(t*a/2^r), r in {18,28}. */
    int32_t u=t*(a>>18);
    int32_t v=t*(int32_t)(((uint32_t)a>>4)&16383u);
    int32_t w=t*(int32_t)(a&15);
    return (u+((v+(w>>4))>>14))>>(r-18u);
}
static uint32_t lattice(uint32_t w,uint32_t f,uint32_t narrow)
{
    uint32_t j=(w-0x3e7e0000u)>>18;
    uint32_t i=j&8191u;
    if (i>=128u) return 0;
    uint32_t g=f==2u ? 4u : 2u*f+(j>>13);
    const struct tuple *r=bank+((g<<7)+i);
    int32_t t=(int32_t)(w<<14);
    int32_t k=(int32_t)((uint32_t)r->B<<19);
    int32_t v,u;
    uint32_t p;
    if (narrow) {
        int32_t x=t>>14;
        v=r->B+(((k>>19)*x)>>5);
        u=r->A+short_high(x,v,28);
        p=r->P+(uint32_t)short_high(x,u,18);
    } else {
        v=r->B+mulh(t>>6,k);
        u=r->A+mulh(t>>10,v);
        p=r->P+(uint32_t)mulh(t,u);
    }
    if (!(p&(28u<<f))) return 1;
    uint32_t base=f==0u ? 0x3b800000u : f==1u ? 0x3c000000u :
        0x3d800000u|(w&0x80000000u);
    return base+(p>>(5u+f));
}
