/* Diagnostic consumers of a certified normalized E=e^-z and candidate. */
#define CM_Q 1073741824u
#define CM_MASK 8388607u

static inline uint32_t lift_commit(uint32_t word, uint32_t z, uint32_t d, uint32_t b)
{
    uint32_t mask = 0u - (z >> 31);
    uint32_t mag = (z ^ mask) - mask;
    uint32_t r = mag - (d >> 1) + b;
    if (r <= b+b) return 0u;
    uint32_t a = 1u ^ (r >> 31);
    return word + ((a ^ mask) - mask);
}

static inline uint32_t mant(uint32_t c) { return (c & CM_MASK) | 8388608u; }
static inline uint32_t places(uint32_t c) { return 150u - ((c >> 23) & 255u); }
static inline uint32_t decay(uint32_t m, uint32_t n) { return n < 32u ? m >> n : 0u; }

uint32_t cm_sigmoid(uint32_t w, uint32_t c, uint32_t m, uint32_t n)
{
    if (!(c & CM_MASK)) return 0u; /* uneven lower midpoint at a binade start */
    uint32_t d = CM_Q + decay(m,n);
    uint32_t p = (w >> 31) ? m << ((places(c)-n) & 31u) : 0u;
    return lift_commit(c, p - mant(c)*d, d, 33554432u);
}

uint32_t cm_tanh(uint32_t w, uint32_t c, uint32_t m, uint32_t n)
{
    (void)w; /* c already carries the sign, validity is the caller contract */
    if (!(c & CM_MASK)) return 0u;
    uint32_t d = CM_Q + decay(m,n);
    uint32_t s = places(c);
    uint32_t x = (s >= n) ? m << ((s-n) & 31u) : m >> ((n-s) & 31u);
    return lift_commit(c, 0u - x - mant(c)*d, d, 167772162u);
}

uint32_t cm_exp(uint32_t w, uint32_t c, uint32_t m, uint32_t n)
{
    (void)n;
    if (!(c & CM_MASK)) return 0u;
    if (w >> 31)
        return lift_commit(c, (m << 23) - (c << 30), CM_Q, 16777216u);
    return lift_commit(c, 0u - mant(c)*m, m, 16777216u);
}

/* More optimistic than the intended interface: a prepared *exact* aligned
 * denominator and high-rank phase; no seam, error term, or adjacent repair.
 * Do not count this as an input/candidate producer. */
uint32_t cm_cell(uint32_t c, uint32_t phase, uint32_t d)
{
    uint32_t z = phase - (c & 255u)*d;
    uint32_t h = (d - 1u) >> 1;
    return z + h <= h+h ? c : 0u;
}
