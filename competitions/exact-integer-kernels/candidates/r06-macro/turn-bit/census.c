/* Convert every unresolved input into the lower endpoint of an allowed
   half-circle of affine labels. Targets supplied by the independent oracle. */
uint32_t constraints(uint32_t g,uint32_t row,const uint32_t *truth,struct query *out,
                     uint32_t *counts)
{
    const struct pair *r=bank+256*g+row;
    uint32_t off=g==0u?0xbeffffffu:g==1u?0xbf7fffffu:0xbc800000u;
    uint32_t scale=g==2u?0x40000000u:0x20000000u;
    for (uint32_t j=0;j<131072u;j++) {
        uint32_t z=(row<<17)+j;
        uint32_t w=g==2u ? off+z : off-z;
        uint32_t ans=truth[g==2u ? j : 131071-j];
        if (g==2u) ans|=0x80000000u;
        uint32_t y=span(w,g,0);
        if (y!=span(w,g,1) || !y || (y>1u && y!=ans)) return 1;
        if (y>1u) { counts[0]++; continue; }
        if (!r->b && !r->d) { counts[1]++; continue; }
        uint32_t k=(r->b&(g==2u?127u:511u))*z;
        uint32_t l=r->b+(k>>(g==2u?2:3));
        uint32_t prod=l*z;
        uint32_t high=g==2u ? (uint32_t)(((int64_t)(int32_t)l*z)>>25) :
            (uint32_t)(((uint64_t)l*z)>>25);
        uint32_t p=high+r->d;
        uint32_t a=g==2u ? w-(p>>8) : (g==0u?0x3f000000u:0x3e800000u)+(p>>8);
        uint32_t turn=g==2u ? ans-a : a-ans;
        if (turn>1u || (p&255u)>=(scale>>25)) return 2;
        uint32_t n=counts[2]+counts[3];
        out[n].x=z;
        out[n].low=turn*scale;
        out[131072u+n].x=z;
        out[131072u+n].low=(turn*scale-prod)&(2*scale-1);
        counts[2+turn]++;
    }
    return 0;
}
