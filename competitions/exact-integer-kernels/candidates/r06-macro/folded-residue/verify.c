/* Native diagnostic wrappers only. A decline really runs the pinned exact-c. */
uint32_t fr_crt(uint32_t);
uint32_t fr_split(uint32_t);
uint32_t fr_unchecked(uint32_t);

uint32_t fr_closed(uint32_t w)
{
    uint32_t r=fr_crt(w);
    return r ? r : eik_exp(w);
}

uint32_t fr_sweep(uint32_t lo, uint32_t n, uint32_t stat[3], uint32_t first[3])
{
    for (uint32_t i=0; i<n; ++i) {
        uint32_t w=lo+i, c=fr_crt(w), k=fr_split(w), y=eik_exp(w);
        if (c!=k || (c && c!=y)) return w;
        ++stat[c ? 0u : 1u];
        uint32_t v=fr_unchecked(w);
        if (v && v!=y) {
            ++stat[2];
            if (first[0]==0u) {
                first[0]=w;
                first[1]=v;
                first[2]=y;
            }
        }
    }
    return 0u;
}
