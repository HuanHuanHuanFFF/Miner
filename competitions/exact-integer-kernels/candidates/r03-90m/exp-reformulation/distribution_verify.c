#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <time.h>

uint32_t probe_exp(uint32_t w);
uint32_t baseline_exp(uint32_t w);
uint32_t template_exp(uint32_t w);

int main(int argc, char **argv)
{
    if (argc != 2) return 3;
    FILE *file = fopen(argv[1], "rb");
    if (!file) return 4;
    const char *names[] = {"typical", "exploratory_wide", "uniform"};
    for (unsigned block = 0; block < 3; ++block) {
        uint32_t accepted = 0, fallback = 0, check = 0;
        clock_t start = clock();
        for (unsigned i = 0; i < 200000; ++i) {
            uint32_t word;
            if (fread(&word, 4, 1, file) != 1) return 5;
            uint32_t answer = probe_exp(word);
            if (!answer) { ++fallback; continue; }
            ++accepted;
            uint32_t ref = baseline_exp(word);
            if (answer != ref) {
                printf("parent mismatch: %08" PRIx32 " %08" PRIx32 " %08" PRIx32 "\n", word,ref,answer);
                return 1;
            }
            if ((i & 127u) == 0) {
                ref = template_exp(word);
                if (answer != ref) {
                    printf("template mismatch: %08" PRIx32 " %08" PRIx32 " %08" PRIx32 "\n",word,ref,answer);
                    return 2;
                }
                ++check;
            }
        }
        printf("set=%s accepted=%u fallback=%u template_samples=%u seconds=%.6f\n", names[block], accepted, fallback,check,(double)(clock()-start)/CLOCKS_PER_SEC);
    }
    fclose(file);
    return 0;
}
