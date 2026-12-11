/* Host-only complete exp[-2,-1] differential on every accepted word. */
#include <inttypes.h>
#include <stdio.h>
#include EIK_R05_PROBE

uint32_t reference_exp(uint32_t w);

int main(void)
{
    uint32_t accept = 0;
    for (uint32_t w = 0xbf800000u; w < 0xc0000000u; ++w) {
        uint32_t fast = eik_r05_one_load_exp(w);
        if (fast != 0) {
            ++accept;
            uint32_t exact = reference_exp(w);
            if (fast != exact) {
                fprintf(stderr, "word %08" PRIx32 " candidate %08" PRIx32
                        " reference %08" PRIx32 "\n", w, fast, exact);
                return 1;
            }
        }
    }
    printf("{\"inputs\":8388608,\"accepted\":%" PRIu32 ",\"mismatches\":0}\n", accept);
    return 0;
}
