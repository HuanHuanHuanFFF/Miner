/* Host-only search over development words, with exact rational comparisons. */
#include <stdint.h>

uint32_t s0_exp(uint32_t), s0_tanh(uint32_t), s0_sigmoid(uint32_t);
uint32_t s1_exp(uint32_t), s1_tanh(uint32_t), s1_sigmoid(uint32_t);

typedef uint32_t (*fn)(uint32_t);
uint32_t projection(unsigned lane, uint32_t *out)
{
    static const fn f0[] = {s0_sigmoid, s0_sigmoid, s0_tanh, s0_exp, s0_exp};
    static const fn f1[] = {s1_sigmoid, s1_sigmoid, s1_tanh, s1_exp, s1_exp};
    static const uint32_t base[] = {0x3f800000u, 0xbf800000u, 0x3f000000u, 0x3f800000u, 0xbf800000u};
    fn a = f0[lane], b = f1[lane];
    for (uint32_t u = 0; u < (1u << 23); ++u) {
        uint32_t w = base[lane] + u;
        uint32_t y = a(w);
        if (y != b(w))
            return u + 1;
        out[u] = y;
    }
    return 0;
}

struct endpoint { int64_t num, den; uint32_t j0, j1; };
struct slopes { struct endpoint lower, upper; uint64_t constraints; };

static inline void pair(const uint32_t *a, const uint32_t *b, int sa, int sb,
                        uint32_t i, uint32_t j, struct slopes *out)
{
    int64_t x = sa * ((int64_t)a[j] - a[i]), y = sb * ((int64_t)b[j] - b[i]);
    struct endpoint *l = &out->lower, *r = &out->upper;
    ++out->constraints;
    if ((y - 1) * l->den > l->num * (x + 1))
        *l = (struct endpoint){y - 1, x + 1, i, j};
    if (x > 1 && (r->den == 0 || (y + 1) * r->den < r->num * (x - 1)))
        *r = (struct endpoint){y + 1, x - 1, i, j};
}

/* Exact all-pair test for small residual domains, otherwise an exact
 * necessary screen using endpoint and midpoint stars, each at every j.
 * A failing interval yields a certificate; passing stars is not feasibility.
 */
void slope_screen(const uint32_t *a, const uint32_t *b, int sa, int sb,
                  uint32_t n, unsigned all_pairs, struct slopes *out)
{
    *out = (struct slopes){{0, 1, 0, 0}, {1, 0, 0, 0}, 0};
    if (all_pairs) {
        for (uint32_t i = 0; i + 1 < n; ++i)
            for (uint32_t j = i + 1; j < n; ++j)
                pair(a, b, sa, sb, i, j, out);
    } else {
        const uint32_t m = n >> 1;
        for (uint32_t j = 0; j < n; ++j) {
            if (j)
                pair(a, b, sa, sb, 0, j, out);
            if (j != n - 1)
                pair(a, b, sa, sb, j, n - 1, out);
            if (j < m)
                pair(a, b, sa, sb, j, m, out);
            if (j > m)
                pair(a, b, sa, sb, m, j, out);
        }
    }
}
