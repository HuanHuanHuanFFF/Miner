/* Check every word in each advertised signed binade, using odd symmetry
 * to compute both signs. This drives the emitted code rather than a model. */
#include <inttypes.h>
#include <stdio.h>
#include EIK_R05_PROBE

uint32_t reference_tanh(uint32_t w);

int main(void)
{
    uint32_t n = 0;
#if EIK_R05_SPARSE
    const uint32_t stride = 0x1ffbu;
#else
    const uint32_t stride = 1u;
#endif
    for (uint32_t e = 115; e < 120; ++e) {
        for (uint32_t u = 0; u < 0x800000u; u += stride) {
            uint32_t w = (e << 23) | u;
            uint32_t a = eik_r05_wide_rank(w, e);
            uint32_t got = reference_tanh(w);
            if (a != got || eik_r05_wide_rank(w | 0x80000000u, e) != (got | 0x80000000u)) {
                fprintf(stderr, "%08" PRIx32 ": %08" PRIx32 " != %08" PRIx32 "\n", w, a, got);
                return 1;
            }
            ++n;
        }
    }
    printf("{\"positive_reference_words\":%" PRIu32
           ",\"both_signs_candidate_words\":%" PRIu32 ",\"mismatch\":0}\n", n, 2*n);
    return 0;
}
