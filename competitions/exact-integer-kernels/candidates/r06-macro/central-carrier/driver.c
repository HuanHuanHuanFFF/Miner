uint32_t closed(uint32_t w)
{
    uint32_t y=tangent(w);
    return y<2u?eik_tanh(w):y;
}

uint32_t population(uint32_t *out)
{
    for (uint32_t j=0;j<129u;++j) {
        uint32_t base=0x3f7e0000u+(j<<17);
        for (uint32_t k=0;k<131072u;++k) {
            uint32_t w=base+k;
            uint32_t a=tangent(w),b=tangent(w|0x80000000u), expected=0;
            if (w>=0x3f7fe000u && w<0x407fe000u) {
                uint32_t i=(w-0x3f7fe000u)/16384u;
                int64_t t=(int64_t)w-0x3f800000u-16384*i;
                int64_t C=bank[i].C<<9;
                int64_t v=bank[i].U+(int64_t)(bank[i].C>>23)*t;
                int64_t p=C+v-(((v>>13)*t)>>10);
                if (p<0 || p>=4294967296LL) return w;
                expected=(p%512<32)?1u:0x3f000000u+(uint32_t)(p/512);
            }
            if (a!=expected || b!=(a<2u?a:(a|0x80000000u))) return w;
            ++out[3*j+(a<2u?a:2u)];
        }
    }
    return 0;
}
