/* Laboratory only. 'lane' is fixed by the natural-row census, not scored data. */
void ranks(uint32_t lane, uint32_t start, uint32_t n, uint32_t *out)
{
    for (uint32_t j = 0; j < n; ++j) {
        uint32_t w = start + j;
        if (lane < 2u)
            out[j] = eik_exp(w | ((lane & 1u) << 31));
        else if (lane < 4u)
            out[j] = eik_sigmoid(w | ((lane & 1u) << 31));
        else
            out[j] = eik_tanh(w);
    }
}
