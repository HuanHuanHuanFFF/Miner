struct pair { uint32_t b,d; };
/* TABLE */
static uint32_t high16(uint32_t x,uint32_t y) {
    uint32_t a=x>>16,b=x&65535u,c=y>>16,d=y&65535u;
    uint32_t t=a*d+((b*d)>>16);
    uint32_t v=b*c+(t&65535u);
    return a*c+(t>>16)+(v>>16);
}
uint32_t span(uint32_t w,uint32_t f,uint32_t split) {
    uint32_t z=(f==2u)?w-0xbc800000u:(f==1u?0xbf7fffffu:0xbeffffffu)-w;
    if (z>>25) return 0;
    const struct pair *r=bank+(f<<8)+(z>>17);
    uint32_t L=r->b+(((r->b&(f==2u?127u:511u))*z)>>(f==2u?2:3));
    uint32_t u=z<<7;
    uint32_t h;
    if (split) {
        h=high16(u,L);
        if (f==2u) h-=u&(0u-(L>>31));
    } else if (f==2u) {
        h=(uint32_t)(((int64_t)(int32_t)L*u)>>32);
    } else {
        h=(uint32_t)(((uint64_t)u*L)>>32);
    }
    uint32_t p=r->d+h;
    if (!(p&(f==2u?224u:240u))) return 1;
    if (f==2u) return w-(p>>8);
    return (f==0u?0x3f000000u:0x3e800000u)+(p>>8);
}
