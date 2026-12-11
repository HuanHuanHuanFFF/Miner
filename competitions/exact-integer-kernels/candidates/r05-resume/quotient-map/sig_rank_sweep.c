/* Native host driver only. */
#include <stdint.h>

uint32_t leaf_sig_rank(uint32_t);
uint32_t leaf_sig_raw(uint32_t);

void sig_rank_bulk(uint32_t unchecked, uint32_t w, uint32_t n, uint32_t *out)
{
    uint32_t (*fn)(uint32_t) = unchecked ? leaf_sig_raw : leaf_sig_rank;
    for (uint32_t i = 0; i < n; ++i)
        out[i] = fn(w+i);
}
