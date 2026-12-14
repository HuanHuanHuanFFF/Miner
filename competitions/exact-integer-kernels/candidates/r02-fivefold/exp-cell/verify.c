#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>

uint32_t probe_exp(uint32_t w);
uint32_t baseline_exp(uint32_t w);
uint32_t template_exp(uint32_t w);

int main(void)
{
    uint32_t verified[2] = {0, 0};
    uint32_t fallback[2] = {0, 0};
    uint32_t independent_samples = 0;

    for (uint32_t offset = 0; offset < 0x01000000u; ++offset) {
        uint32_t word = 0xbf800000u + offset;
        uint32_t answer = probe_exp(word);
        uint32_t binade = offset >> 23;
        if (answer == 0) {
            ++fallback[binade];
            continue;
        }

        uint32_t expected = baseline_exp(word);
        if (expected != answer) {
            printf("parent mismatch: %08" PRIx32 " %08" PRIx32 " %08" PRIx32 "\n", word, expected, answer);
            return 1;
        }
        ++verified[binade];

        /* Include cell boundaries and a fixed offset within each 4,096-word block. */
        uint32_t suffix = offset & 0xfffu;
        if (suffix == 0 || suffix == 997u || suffix == 4095u) {
            uint32_t reference = template_exp(word);
            if (reference != answer) {
                printf("template mismatch: %08" PRIx32 " %08" PRIx32 " %08" PRIx32 "\n", word, reference, answer);
                return 2;
            }
            ++independent_samples;
        }
    }

    for (uint32_t i = 0; i < 2; ++i) {
        printf("binade=%" PRIu32 " verified=%" PRIu32 " fallback=%" PRIu32 "\n", i, verified[i], fallback[i]);
    }
    printf("template_samples=%" PRIu32 "\n", independent_samples);
    return 0;
}
