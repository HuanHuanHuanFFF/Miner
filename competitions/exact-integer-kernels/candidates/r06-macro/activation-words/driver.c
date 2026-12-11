uint32_t handoff(uint32_t w, uint32_t tan)
{
    uint32_t y = project(w,tan);
    return y ? y : (tan ? eik_tanh(w) : eik_sigmoid(w));
}
void counts(uint32_t base, uint32_t tan, uint32_t *out)
{
    uint32_t n=0;
    for (uint32_t i=0; i<16384u; ++i)
        n += project(base+i,tan)!=0;
    *out=n;
}
