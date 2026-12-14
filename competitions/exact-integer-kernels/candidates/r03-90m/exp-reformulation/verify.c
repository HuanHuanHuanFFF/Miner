#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

uint32_t probe_exp(uint32_t w);
uint32_t baseline_exp(uint32_t w);
uint32_t template_exp(uint32_t w);

int main(int argc, char **argv)
{
    uint32_t step = argc > 1 ? (uint32_t)strtoul(argv[1], 0, 0) : 1u;
    uint32_t used[2][7] = {{0}}, deferred[2][7] = {{0}};
    uint32_t references = 0;
    clock_t start = clock();
    for (uint32_t sn = 0; sn < 2; ++sn) {
        for (uint32_t offset = 0; offset < 0x03800000u; offset += step) {
            uint32_t word = (sn << 31) | (0x3d800000u + offset);
            uint32_t answer = probe_exp(word);
            uint32_t binade = offset >> 23;
            if (!answer) { ++deferred[sn][binade]; continue; }
            uint32_t reference = baseline_exp(word);
            if (answer != reference) {
                printf("parent mismatch: %08" PRIx32 " %08" PRIx32 " %08" PRIx32 "\n", word, reference, answer);
                return 1;
            }
            ++used[sn][binade];
            if ((offset & 0x3ffffu) <= 2u || (offset & 0x3ffffu) >= 0x3fffeu) {
                reference = template_exp(word);
                if (answer != reference) {
                    printf("template mismatch: %08" PRIx32 " %08" PRIx32 " %08" PRIx32 "\n", word, reference, answer);
                    return 2;
                }
                ++references;
            }
        }
    }
    for (uint32_t sn = 0; sn < 2; ++sn)
        for (uint32_t e = 0; e < 7; ++e)
            printf("sign=%u binade=%d accepted=%u fallback=%u\n", sn, (int)e-4, used[sn][e], deferred[sn][e]);
    printf("step=%u template_samples=%u seconds=%.6f\n", step, references, (double)(clock()-start)/CLOCKS_PER_SEC);
    return 0;
}
