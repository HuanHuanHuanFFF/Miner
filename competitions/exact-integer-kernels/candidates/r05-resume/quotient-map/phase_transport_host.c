/* Host-only census for an exact, open RNE cell of rounded sigmoid(-x).
   Not a deployable kernel: uses integer division to round endpoint ratios. */
#include <stdint.h>

static uint32_t latent_q27(uint32_t z)
{
    /* Audit domain sigmoid(-[1,2]): exponents -4 through -2. */
    return ((z & 0x7fffffu) | 0x800000u) << ((z >> 23) - 123u);
}

static uint32_t ratio(uint32_t n, uint32_t d, uint32_t up)
{
    /* In the measured domain all endpoint outputs are normal and positive. */
    int e = __builtin_clz(d) - __builtin_clz(n);
    if (e >= 0 ? (uint64_t)n < ((uint64_t)d << e)
               : ((uint64_t)n << -e) < d)
        --e;
    uint64_t p = (uint64_t)n << (23-e);
    uint32_t q = (uint32_t)(p/d), r = (uint32_t)(p-(uint64_t)q*d);
    /* Directed open interval: at midpoint choose the one-sided limit. */
    q += (2u*r > d) || (2u*r == d && up);
    return ((uint32_t)(e+126) << 23) + q;
}

static uint32_t project(uint32_t f, uint32_t z, uint32_t up)
{
    const uint32_t s = 1u<<28;
    if (f == 0u)
        return ratio(s-z,s,up);      /* sigmoid(+x) */
    if (f == 1u)
        return ratio(s-2u*z,s,up);   /* tanh(x/2) */
    if (f == 2u)
        return ratio(s-z,z,up);      /* exp(+x) */
    return ratio(z,s-z,up);          /* exp(-x) */
}

void transport(uint32_t f, uint32_t n, const uint32_t *latent,
               uint32_t *lower, uint32_t *upper)
{
    for (uint32_t i=0;i<n;++i) {
        const uint32_t z = latent[i];
        const uint32_t v = latent_q27(z);
        const uint32_t l = v+latent_q27(z-1u);
        const uint32_t h = v+latent_q27(z+1u);
        const uint32_t a = f == 3u ? l : h, b = f == 3u ? h : l;
        lower[i]=project(f,a,1u);
        upper[i]=project(f,b,0u);
    }
}
