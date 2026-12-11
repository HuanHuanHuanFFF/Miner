#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

uint32_t eik_tanh(uint32_t);
uint32_t ref50a_tanh(uint32_t);
uint32_t ref50b_tanh(uint32_t);
uint32_t exact_tanh(uint32_t);

static void compare(uint32_t w, uint32_t got, uint32_t ref, const char *src)
{
    if (got == ref)
        return;
    fprintf(stderr, "%s %08x: %08x != %08x\n", src, w, got, ref);
    exit(1);
}

int main(void)
{
    const uint32_t lo = 0x40480000u, hi = 0x40800000u;
    uint32_t exact_count = 0, jumps = 0;
    static const uint32_t beyond[] = {
        0, 0x80000000u, 1, 0x80000001u, 0x4047ffffu, 0xc047ffffu,
        0x40800000u, 0xc0800000u, 0x40800001u, 0x7f800000u, 0xff800000u,
        0x7f800001u, 0xff800001u, 0xffffffffu,
    };
    for (unsigned i=0; i<sizeof beyond / sizeof beyond[0]; ++i)
        compare(beyond[i], eik_tanh(beyond[i]), 0u, "outside");
    uint32_t last = 0;
    for (uint32_t w = lo; w < hi; ++w) {
        uint32_t y = eik_tanh(w), wn = w | 0x80000000u, yn = eik_tanh(wn);
        if (y == 0)
            return 2;
        compare(w, y, ref50a_tanh(w), "selector 0");
        compare(w, y, ref50b_tanh(w), "selector 1");
        compare(wn, yn, ref50a_tanh(wn), "selector 0");
        compare(wn, yn, ref50b_tanh(wn), "selector 1");
        compare(wn, yn, y | 0x80000000u, "oddness");
        /* Exact-c checks both sides of EVERY generated transition. True
         * tanh and nearest rounding are monotone on positive inputs. */
        if (w == lo || w == hi-1u || y != last) {
            compare(w, y, exact_tanh(w), "exact-c");
            compare(wn, yn, exact_tanh(wn), "exact-c");
            exact_count += 2;
        }
        if (w != lo && y != last) {
            ++jumps;
            compare(w-1u, last, exact_tanh(w-1u), "exact-c predecessor");
            compare(wn-1u, last | 0x80000000u, exact_tanh(wn-1u), "exact-c predecessor");
            exact_count += 2;
        }
        last = y;
    }
    printf("{\"positive_words\":%u,\"domain_words\":%u,\"probe_vs_two_p50_selectors\":%u,"
           "\"exact_c_comparisons\":%u,\"jumps\":%u,\"out_of_domain_tests\":%u}\n",
           hi-lo, 2u*(hi-lo), 4u*(hi-lo), exact_count, jumps,
           (unsigned)(sizeof beyond / sizeof beyond[0]));
    return 0;
}
