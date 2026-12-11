uint32_t probe(uint32_t w,uint32_t f,uint32_t mode)
{
    return payload(w,f,mode);
}
uint32_t closed(uint32_t w,uint32_t f,uint32_t mode)
{
    uint32_t y=payload(w,f,mode);
    if (y) return y;
    return f==0u ? eik_exp(w) : f==1u ? eik_sigmoid(w) : eik_tanh(w);
}
uint32_t population(uint32_t base,uint32_t f,uint32_t *out)
{
    for (uint32_t j=0;j<262144u;++j) {
        uint32_t w=base+j;
        uint32_t a=payload(w,f,0);
        uint32_t b=payload(w,f,1);
        if (a && b && a!=b) return w;
        out[(a!=0u)+2u*(b!=0u)]++;
    }
    return 0;
}
