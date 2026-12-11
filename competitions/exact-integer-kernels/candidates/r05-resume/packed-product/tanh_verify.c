#include <stdint.h>
#include <stdio.h>

uint32_t eik_tanh(uint32_t w);
uint32_t exact_tanh(uint32_t w);

int main(void)
{
    static const uint32_t beyond[] = {
        0, 1, 0x80000000u, 0x80000001u, 0x3effffffu, 0x3f800000u,
        0x3f800001u, 0x7f800000u, 0xff800000u, 0x7f800001u,
        0xff800001u, 0xffffffffu, 0xbf000000u, 0xbf7fffffu,
    };
    for (unsigned i = 0; i < sizeof beyond / sizeof beyond[0]; ++i) {
        if (eik_tanh(beyond[i]) != 0) {
            fprintf(stderr, "unexpected domain hit: %08x\n", beyond[i]);
            return 1;
        }
    }
    uint32_t hit[8] = {0}, missed = 0, near_ref_count = 0;
    for (uint32_t t = 0; t < (1u << 23); ++t) {
        uint32_t w = 0x3f000000u + t;
        uint32_t y = eik_tanh(w);
        if (y == 0) {
            ++missed;
            continue;
        }
        uint32_t ref = exact_tanh(w);
        ++near_ref_count;
        if (y != ref) {
            fprintf(stderr, "exact-c mismatch %08x: %08x != %08x\n", w, y, ref);
            return 1;
        }
        ++hit[t >> 20];
    }
    printf("{\"domain_words\":%u,\"exact_c_comparisons\":%u,\"misses\":%u,"
           "\"out_of_range_tests\":%u,\"hit_octants\":[",
           1u << 23, near_ref_count, missed, (unsigned)(sizeof beyond / sizeof beyond[0]));
    for (unsigned i = 0; i < 8; ++i)
        printf("%s%u", i ? "," : "", hit[i]);
    puts("]}");
    return !near_ref_count;
}
