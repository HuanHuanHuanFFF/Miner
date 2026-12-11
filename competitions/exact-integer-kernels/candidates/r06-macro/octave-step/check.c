/* Host only, not competition source. Independent reference on an entire stratum.
   a is a Q79 normalized lower endpoint at the first input. The next value
   multiplies it by 1 +/- b*2^-79 with an outward one-tick enclosure on b. */
typedef unsigned __int128 big;

static big product(big a,uint64_t b)
{
    return (((a>>64)*b)+(((big)(uint64_t)a*b)>>64))>>15;
}
static uint32_t rne(big a,int32_t base)
{
    int32_t z=(int32_t)(a>>80)-(a<((big)1<<79));
    return ((uint32_t)(base+126+z)<<23)
        +(uint32_t)((a+((big)1<<(55+z)))>>(56+z));
}

uint32_t group(uint32_t w,int32_t e,uint32_t hi,uint64_t lo,uint64_t b,
               uint32_t *out,uint32_t *stats)
{
    big a=((big)hi<<64)|lo, u=a+1;
    for (uint32_t j=0;j<131072;j++) {
        uint32_t y=octave(w+j);
        if (a<((big)1<<78) || u>=((big)1<<81) || u<a) return 1u;
        uint32_t f=rne(a,e);
        if (rne(u,e)!=f) return 2u;
        if (y && y!=f) return 3u;
        out[j]=f;
        stats[y!=0u]++;
        if ((w>>31)==0u) {
            a+=product(a,b);
            u+=product(u,b+1)+1;
        } else {
            a-=product(a,b+1)+1;
            u-=product(u,b);
        }
    }
    stats[2]=(uint32_t)(u-a);
    return 0u;
}
uint32_t probe(uint32_t w) { return octave(w); }
uint32_t closed(uint32_t w) {
    uint32_t t=octave(w);
    return t ? t : eik_exp(w);
}
