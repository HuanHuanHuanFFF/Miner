uint32_t closed(uint32_t w)
{
    uint32_t y=tangent(w);
    return y<2u ? eik_tanh(w) : y;
}

/* Each slot reports outside / declined / hit. Include the previous
   binade's last stratum, which intersects the displaced zero row. */
uint32_t population(uint32_t *out)
{
    for (uint32_t j=0;j<257u;++j) {
        uint32_t base=0x3bfe0000u+(j<<17);
        for (uint32_t k=0;k<131072u;++k) {
            uint32_t w=base+k;
            uint32_t a=tangent(w),b=tangent(w|0x80000000u);
            uint32_t expected=0;
            if (w>=0x3bff8000u && w<0x3dff8000u) {
                uint32_t i=(w-0x3bff8000u)/65536u;
                int64_t t=(int64_t)w-0x3c000000u-65536*i;
                int64_t A=(int16_t)bank[i].ac;
                int64_t H=(int64_t)bank[i].ac>>16;
                int64_t s=A*t+bank[i].u;
                int64_t p=s+(((s>>16)*t)>>7);
                expected=(((uint32_t)p%32768u)<512u) ? 1u : (uint32_t)(w+H+(p>>15));
            }
            if (a!=expected || b!=(a<2u?a:(a|0x80000000u))) return w;
            ++out[j*3u+(a<2u?a:2u)];
        }
    }
    return 0;
}
