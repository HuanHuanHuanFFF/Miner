uint32_t probe(uint32_t w,uint32_t axis)
{
    return step(w,axis);
}
uint32_t close_exp(uint32_t w,uint32_t axis)
{
    uint32_t v=step(w,axis);
    return v ? v : eik_exp(w);
}
uint32_t sweep(uint32_t start,uint32_t n,uint32_t *hits)
{
    for (uint32_t i=0;i<n;i++) {
        uint32_t w=start+i;
        uint32_t x=step(w,1);
        if (step(w,0)!=(w<0xc0000000u ? x : 0u)) return w;
        if (x) {
            hits[0]++;
            if (!hits[1]) hits[1]=w;
        } else if (!hits[2]) {
            hits[2]=w;
        }
    }
    return 0;
}
