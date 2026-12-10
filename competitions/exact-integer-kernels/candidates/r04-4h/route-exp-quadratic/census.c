/* Host-only exhaustive probe. Preinclude the pinned eik.h and pass a
 * generated file with no --parent as -DEIK_R04_PROBE='"path/to/probe.inc"'.
 */
#include <assert.h>
#include <inttypes.h>
#include <stdio.h>
#include EIK_R04_PROBE

uint32_t parent_exp(uint32_t w);

int main(void)
{
    assert((-3 >> 1) == -2);
    uint32_t gap = 1, mismatch = 0, live = 0, configured_fail = 0;
    uint32_t first_failure = 0, witness = 0, accepted = 0;
    uint32_t hist[32768] = {0};
    for (uint32_t u = 0; u < 0x1000000u; ++u) {
        uint32_t w = 0xbf800000u + u;
        const struct eik_r04_exp_row *row = &eik_r04_exp_rows[u >> 14];
        int32_t off = eik_r04_exp_offset(u, row->packed);
        uint32_t phase = (uint16_t)off;
        uint32_t distance = phase < 32768u ? phase : 65535u - phase;
        uint32_t good = parent_exp(w);
        uint32_t fast = eik_r04_quad_exp(w);
        if (fast && fast != good) {
            if (configured_fail++ == 0) first_failure = w;
        }
        accepted += fast != 0;
        if (row->upper == 0) {
            assert(!fast);
            continue;
        }
        ++live;
        ++hist[distance];
        if (row->upper - (uint32_t)(off >> 16) != good) {
            ++mismatch;
            if (gap <= distance) {
                gap = distance + 1;
                witness = w;
            }
        }
    }
    uint32_t at_exact_guard = 0;
    for (uint32_t k = gap; k < 32768u; ++k) at_exact_guard += hist[k];
    printf("{\"domain\":16777216,\"live\":%" PRIu32
           ",\"unguarded_mismatches\":%" PRIu32 ",\"minimum_guard\":%" PRIu32
           ",\"guard_witness\":\"%08" PRIx32 "\",\"minimum_guard_accepts\":%" PRIu32
           ",\"configured_guard\":%" PRIu32 ",\"configured_accepts\":%" PRIu32
           ",\"configured_mismatches\":%" PRIu32 ",\"first_failure\":\"%08" PRIx32 "\"}\n",
           live, mismatch, gap, witness, at_exact_guard, EIK_R04_EXP_GUARD,
           accepted, configured_fail, first_failure);
    return configured_fail != 0;
}
