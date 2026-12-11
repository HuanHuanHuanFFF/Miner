#include <inttypes.h>
#include <stdio.h>
#include "probe.inc"

uint32_t reference_exp(uint32_t w);

int main(void)
{
    uint32_t successes = 0, reference_checks = 0;
    if (fq_exp(0xbf7fffffu) != 0 || fq_exp(0xc0000000u) != 0 ||
        fq_exp(0x3f800000u) != 0 || fq_exp(0x7fc12345u) != 0) return 2;
    for (uint32_t w = 0xbf800000u; w < 0xc0000000u; ++w) {
        uint32_t got = fq_exp(w);
        if (!got) return 2;
        if (got == 1) continue;
        ++successes;
        uint32_t expected = reference_exp(w);
        ++reference_checks;
        if (got != expected) {
            fprintf(stderr, "%08" PRIx32 ": %08" PRIx32 " != %08" PRIx32 "\n", w, got, expected);
            return 1;
        }
    }
    printf("{\"inputs\":8388608,\"accepted\":%" PRIu32
           ",\"exact_c_comparisons\":%" PRIu32 ",\"mismatch\":0}\n", successes, reference_checks);
    return 0;
}
