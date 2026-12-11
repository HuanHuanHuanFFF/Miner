/* Host diagnostic only: a decline really executes the pinned reference. */
uint32_t dag_exp(uint32_t);
uint32_t dag_sigmoid(uint32_t);
uint32_t dag_tanh(uint32_t);

static uint32_t probe(uint32_t f, uint32_t w)
{
    if (f == 0u) return dag_exp(w);
    if (f == 1u) return dag_sigmoid(w);
    return dag_tanh(w);
}

static uint32_t exact(uint32_t f, uint32_t w)
{
    if (f == 0u) return eik_exp(w);
    if (f == 1u) return eik_sigmoid(w);
    return eik_tanh(w);
}

uint32_t dag_closed(uint32_t f, uint32_t w)
{
    uint32_t y = probe(f,w);
    return y ? y : exact(f,w);
}

uint32_t dag_sweep(uint32_t f, uint32_t lo, uint32_t n, uint32_t *count)
{
    for (uint32_t i=0; i<n; ++i) {
        uint32_t w = lo+i;
        uint32_t y = probe(f,w);
        if (!y || y != exact(f,w)) return w;
        ++*count;
    }
    return 0u;
}
