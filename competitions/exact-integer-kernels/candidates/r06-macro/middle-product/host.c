uint32_t probe(uint32_t w,uint32_t f,uint32_t mode)
{
    return near(w,f,mode);
}
uint32_t closed(uint32_t w,uint32_t f,uint32_t mode)
{
    uint32_t r=near(w,f,mode);
    if (r) return r;
    return f==0u ? eik_exp(w) : f==1u ? eik_sigmoid(w) : eik_tanh(w);
}
uint32_t volume(uint32_t w,uint32_t f,uint32_t *counters)
{
    for (uint32_t i=0;i<65536;++i) {
        uint32_t a=near(w+i,f,0), b=near(w+i,f,1);
        if (a && b && a!=b) return w+i;
        counters[(a!=0u)+2u*(b!=0u)]++;
    }
    return 0u;
}
