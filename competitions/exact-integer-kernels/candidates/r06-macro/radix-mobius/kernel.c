/* Analytic cuts and reciprocal seeds are prepended by design.py. */

static inline uint32_t mb_hi(uint32_t a, uint32_t b)
{
    uint32_t al = a & 65535u, ah = a >> 16, bl = b & 65535u, bh = b >> 16;
    uint32_t t = ah * bl + ((al * bl) >> 16);
    uint32_t c = (t & 65535u) + al * bh;
    return ah * bh + (t >> 16) + (c >> 16);
}

static inline uint32_t mb_newton(uint32_t d, uint32_t v)
{
    return mb_hi(v, 0x80000000u - mb_hi(d, v)) << 2;
}

/* fn = 0 sigmoid, 1 tanh, 2 exp. 0 means that exact-c must be called. */
static uint32_t mb_fast(uint32_t w, uint32_t fn)
{
    uint32_t e = ((w >> 23) & 255u) - 125u;
    if (e >= 5u)
        return 0u;
    uint32_t x = ((w & 8388607u) | 8388608u) << (e + 3u + (uint32_t)(fn == 1u));
    uint32_t n = (x > mb_cut[16]) ? 16u : 0u;
    if (x > mb_cut[n + 8u]) n += 8u;
    if (x > mb_cut[n + 4u]) n += 4u;
    if (x > mb_cut[n + 2u]) n += 2u;
    if (x > mb_cut[n + 1u]) n += 1u;
    uint32_t r = (x << 3) - mb_log[n];
    uint32_t a = (r >> 31) ? (0u - r) : r;
    uint32_t v = mb_hi(a, a) << 1;
    uint32_t quad = (v >> 9) * 45u + (((v & 511u) * 45u) >> 9);
    uint32_t lin = (a >> 8) * 105u + (((a & 255u) * 105u) >> 8);
    uint32_t c = (1680u << 20) + quad + (mb_hi(v, v) >> 10);
    uint32_t o = lin + ((5u * mb_hi(v, a)) >> 8);
    if (r >> 31) o = 0u - o;
    uint32_t p = c + o, q = c - o;

    uint32_t k = 127u, u, d;
    uint32_t neg = w >> 31;
    if (fn == 2u) {
        if (neg) { u = q; d = p; k -= n; }
        else     { u = p; d = q; k += n; }
    } else {
        uint32_t s = q >> n;
        d = p + s;
        if (fn == 1u) u = p - s;
        else if (neg) { u = q; k -= n; }
        else u = p;
    }

    /* Normalize the projective ratio once, at the common quotient. */
    while (u < d) {
        uint32_t h = u >> 31;
        u <<= 1;
        --k;
        if (h) break;
    }
    uint32_t rem = u - d;
    if (d < 0x80000000u) { d <<= 1; rem <<= 1; }
    uint32_t t = mb_recip[(d >> 23) - 256u];
    t = mb_newton(d, t);
    t = mb_newton(d, t);
    uint32_t y = 0x40000000u + mb_hi(rem, t);

    uint32_t err = (fn == 1u) ? 40u : 24u;
    if (y < 0x40000000u + err || y >= 0x80000000u - err)
        return 0u;
    if (((y + 64u - err) & 127u) > 128u - 2u*err)
        return 0u;
    uint32_t z = ((k - 1u) << 23) + ((y + 64u) >> 7);
    if (fn == 1u) z |= w & 0x80000000u;
    return z;
}
