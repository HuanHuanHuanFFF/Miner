#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

uint32_t eik_exp(uint32_t w);
uint32_t exact_exp(uint32_t w);
uint32_t p50_exp0(uint32_t w);
uint32_t p50_exp1(uint32_t w);

static void same(uint32_t w, uint32_t got, uint32_t ref, const char *label)
{
    if (got == ref)
        return;
    fprintf(stderr, "%s at %08x: %08x != %08x\n", label, w, got, ref);
    exit(1);
}

int main(void)
{
    uint32_t checked_exact = 0, checked_exact_miss = 0, comparisons50 = 0;
    uint32_t hits = 0, misses = 0;
    uint32_t min_hits = 8192, max_hits = 0;
    const uint32_t lo = 0xbf800000u, hi = 0xbfffffffu;
    const uint32_t external[] = {
        0, 0x80000000u, 1, 0x80000001u, 0x3f800000u, lo - 2u, lo - 1u,
        hi + 1u, hi + 2u, 0x7f800000u, 0xff800000u, 0xff800001u, 0xffffffffu,
    };
    for (unsigned i = 0; i < sizeof(external) / sizeof(external[0]); ++i)
        same(external[i], eik_exp(external[i]), 0u, "out-of-domain MISS");
    for (uint32_t j = 0; j < 1024u; ++j) {
        uint32_t row_hits = 0;
        for (uint32_t k = 0; k < 8192u; ++k) {
            uint32_t w = lo + 8192u * j + k;
            uint32_t got = eik_exp(w);
            if (got) {
                ++hits;
                ++row_hits;
                same(w, got, p50_exp0(w), "#50 selector 0");
                same(w, got, p50_exp1(w), "#50 selector 1");
                comparisons50 += 2;
            } else {
                ++misses;
            }
            /* Exact template, regular stride with row-dependent offset
             * plus row endpoints; sample MISSes too, but only for #50. */
#ifdef FULL_EXACT
            if (1) {
#else
            if (k == 0u || k == 8191u || (k + 37u * j) % 509u == 0u) {
#endif
                uint32_t ref = exact_exp(w);
                same(w, p50_exp0(w), ref, "#50 selector 0 vs exact-c");
                same(w, p50_exp1(w), ref, "#50 selector 1 vs exact-c");
                if (got) {
                    same(w, got, ref, "probe vs exact-c");
                    ++checked_exact;
                } else {
                    ++checked_exact_miss;
                }
            }
        }
        if (row_hits != 0u && row_hits < min_hits)
            min_hits = row_hits;
        if (row_hits > max_hits)
            max_hits = row_hits;
    }
    printf("{\"domain_words\":%u,\"hits\":%u,\"misses\":%u,\"probe_vs_50\":%u,"
           "\"probe_vs_exact_c\":%u,\"p50_vs_exact_c_total\":%u,"
           "\"exact_grid_miss_words\":%u,\"out_of_domain_miss_words\":%u,"
           "\"min_hits_live_row\":%u,\"max_hits_live_row\":%u}\n",
           hi - lo + 1u, hits, misses, comparisons50,
           checked_exact, 2u * (checked_exact + checked_exact_miss),
           checked_exact_miss, (unsigned)(sizeof(external) / sizeof(external[0])),
           min_hits, max_hits);
    return hits == 0u;
}
