/* Each previously five-field row always had the same T base, K and rotate;
 * its row-specific multiplier was -(512<<s). Keep the raw quotient for
 * gather and exponent formation; rotate only for the original correction. */
static inline uint32_t r05_short_exp_neg(uint32_t w, uint32_t s)
{
    struct r05_x2 r = r05_x_neg[s];
    uint32_t q = (((w >> 9) * r.c) + r.b) >> 15;
    uint32_t p = q * 1317922824u - (w << (s+9u));
    uint32_t T = t_eps[q & 511u].t_aux;
    int32_t i = (int32_t)p;
    int32_t S = (int32_t)(T >> 22) * (i >> 10);
    int32_t D = (int32_t)((T << 10) >> 17) + (S >> 17);
    S += (D * (i >> 16)) >> 9;
    uint32_t z = T + (uint32_t)(S >> 9);
    if (z < 0x80000000u) return t_exp_tail(p,q,z);
    if ((z & 255u) > 4u) return (z >> 8) + ((q >> 9) << 23);
    return t_exp_res(p,(q>>9)|(q<<23),z);
}

static inline uint32_t r05_short_exp_pos(uint32_t w, uint32_t s)
{
    struct r05_x2 r = r05_x_pos[s];
    uint32_t q = (r.b - ((w >> 9) * r.c)) >> 15;
    uint32_t p = 0u - (w << (s+9u)) - q*1317922824u;
    uint32_t T = t_eps[q & 511u].t_aux;
    int32_t i = (int32_t)p;
    int32_t S = (int32_t)(T >> 22) * (i >> 10);
    int32_t D = (int32_t)((T << 10) >> 17) - (S >> 17);
    S += (D * (i >> 16)) >> 9;
    uint32_t z = T - (uint32_t)(S >> 9);
    if (z < 0x80000000u) return t_exp_tail(0u-p,q,z);
    if ((z & 255u) >= 7u) return (z >> 8) + ((q >> 9) << 23);
    return t_exp_res(0u-p,(q>>9)|(q<<23),z);
}
