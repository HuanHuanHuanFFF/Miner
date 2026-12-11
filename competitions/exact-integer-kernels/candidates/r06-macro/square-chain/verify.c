/* Diagnostic only; use the separately compiled official entry as oracle. */
uint32_t sq3_exp(uint32_t);
uint32_t sq3_unchecked(uint32_t);

uint32_t sq3_sweep(uint32_t lo, uint32_t n, uint32_t count[3], uint32_t first[3])
{
    for (uint32_t i=0; i<n; ++i) {
        uint32_t w=lo+i, y=sq3_exp(w), r=eik_exp(w), u=sq3_unchecked(w);
        if (y && y!=r) return w;
        ++count[y ? 0u : 1u];
        if (r!=u) {
            ++count[2];
            if (!first[0]) {
                first[0]=w;
                first[1]=u;
                first[2]=r;
            }
        }
    }
    return 0u;
}

uint32_t sq3_closed(uint32_t w)
{
    uint32_t y=sq3_exp(w);
    return y ? y : eik_exp(w);
}
