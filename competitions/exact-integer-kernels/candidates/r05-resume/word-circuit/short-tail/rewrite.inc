/*
 * Typed substitute for the one live Thumb t_tw_low2 call. Scope established
 * by the original caller, not by a scoring/workload predicate. No new table.
 * Keep original t_pd_de2 available for ambiguous phases.
 */
static inline uint32_t st_low2(uint32_t w, const struct t_ep *r)
{
    uint32_t f = w & 0x3fffu;
    uint32_t i = r->t_v + (((r->t_q >> 16) * (f >> 4)) >> 12);
    uint32_t z = r->t_p + (((i >> 6) * f) >> 10);
    uint32_t m = (w & 0x7fffffu) + 0x800000u;
    uint32_t g = ((m << 8) + 199u) - (z >> 6);
    uint32_t base = (w & 0xff800000u) - 0x01000000u;
    if ((g & 127u) >= 6u)
        return base + (g >> 7);
    uint32_t mu = (g + 1u) >> 7;
    return t_pd_de2(w, (4u*m + 1u) - 2u*mu, base + mu - 1u);
}
