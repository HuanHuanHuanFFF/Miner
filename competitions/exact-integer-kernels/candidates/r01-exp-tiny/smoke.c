#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>

uint32_t eik_exp(uint32_t x);
uint32_t baseline_exp(uint32_t x);
uint32_t template_exp(uint32_t x);

int main(void)
{
    uint32_t state = 0x93b0151fu;
    const uint32_t boundaries[] = {0u, 0x33000000u, 0x33800000u,
                                   0x80000000u, 0xb3000000u, 0xb3800000u};
    for (unsigned i = 0; i < sizeof(boundaries) / sizeof(boundaries[0]); ++i) {
        for (uint32_t j = 0; j < 2048u; ++j) {
            uint32_t word = boundaries[i] + j - 1024u;
            uint32_t expected = template_exp(word);
            uint32_t actual = eik_exp(word);
            if (actual != expected) {
                printf("reference mismatch %08" PRIx32 " %08" PRIx32 " %08" PRIx32 "\n", word, expected, actual);
                return 1;
            }
        }
    }
    for (unsigned i = 0; i < 1048576u; ++i) {
        state ^= state << 13;
        state ^= state >> 17;
        state ^= state << 5;
        if (eik_exp(state) != baseline_exp(state)) {
            printf("parent mismatch %08" PRIx32 "\n", state);
            return 2;
        }
    }
    puts("PASS: official template boundary checks=12288; parent differential checks=1048576; seed=0x93b0151f");
    return 0;
}
