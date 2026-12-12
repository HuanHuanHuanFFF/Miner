/* Host only. Q79 interval for exp(2x); tanh is the ratio (q-1)/(q+1).
   Exponent of the denominator is not needed for this quotient. */
static uint32_t tangent_rank(big q)
{
    big a=q-((big)1<<79), b=q+((big)1<<79);
    uint32_t e=126;
    while (a<b) { a<<=1; --e; }
    return (e<<23)+(((uint32_t)((a<<24)/b)+1u)>>1);
}

uint32_t check_tan(uint32_t w,uint32_t high,uint64_t low,uint64_t inc,
                   uint32_t *stats,uint32_t *values)
{
    big a=((big)high<<64)+low, b=a+1;
    for (uint32_t j=0;j<131072;j++) {
        if (!(a>((big)1<<79) && a<b && b<((big)1<<80))) return 1;
        uint32_t y=tangent_rank(a);
        if (y!=tangent_rank(b)) return 2;
        uint32_t u=tangent(w+j), v=tangent((w+j)|0x80000000u);
        if (u>=2u && u!=y) return 3;
        if (v!=(u<2u?u:(y|0x80000000u))) return 4;
        ++stats[u<2u?u:2u];
        values[j]=y;
        a+=product(a,inc);
        b+=product(b,inc+1)+1;
    }
    return 0;
}
uint32_t compare_exp(uint32_t w,const uint32_t *values,uint32_t *counts)
{
    for (uint32_t j=0;j<131072;j++) {
        uint32_t v=span(w+j,0);
        if (v==0 || v!=span(w+j,1) || (v>1 && v!=values[j])) return 5;
        uint32_t k=(0xc0ffffffu-w-j)>>13;
        ++counts[v>1u?2u:(bank[k].d || bank[k].b)?1u:0u];
    }
    return 0;
}
