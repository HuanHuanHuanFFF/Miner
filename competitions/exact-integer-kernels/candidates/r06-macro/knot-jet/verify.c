/* The host diagnostic really calls the separate pinned reference on declines. */
uint32_t kj_exp(uint32_t);
uint32_t kj_unchecked(uint32_t);

uint32_t kj_closed(uint32_t w)
{
    uint32_t y = kj_exp(w);
    return y ? y : eik_exp(w);
}

uint32_t kj_sweep(uint32_t lo, uint32_t n, uint32_t count[4], uint32_t first[3])
{
    for (uint32_t i=0; i<n; ++i) {
        uint32_t w=lo+i, y=kj_exp(w), u=kj_unchecked(w), e=eik_exp(w);
        if (y && (y!=u || y!=e)) return w;
        ++count[y ? 0u : u ? 1u : 2u];
        if (u && u!=e) {
            ++count[3];
            if (!first[0]) {
                first[0]=w;
                first[1]=u;
                first[2]=e;
            }
        }
    }
    return 0;
}
