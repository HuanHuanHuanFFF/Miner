uint32_t close_exp(uint32_t w, uint32_t dual)
{
    uint32_t y = dual ? paired(w) : positive(w);
    return y ? y : eik_exp(w);
}

/* Exhaust dispatch and coincident hits. Independent oracle comparisons
   are separate, on the endpoints/interior and public development grid. */
uint32_t population(uint32_t base, uint32_t *hits)
{
    for (uint32_t i = 0; i < 16384u; ++i) {
        uint32_t w = base + i;
        uint32_t x = positive(w), y = paired(w);
        if (x != (w >> 31 ? 0u : y)) return w;
        *hits += (y != 0u);
    }
    return 0;
}
