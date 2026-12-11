/* Host driver. Not included in the integer C11 probe. */
#include <stdint.h>

uint32_t leaf_coarse(uint32_t);
uint32_t leaf_cut(uint32_t);
uint32_t leaf_reuse(uint32_t);

void leaf_bulk(uint32_t variant, uint32_t start, uint32_t n, uint32_t *out)
{
    uint32_t (*fn)(uint32_t) = variant == 0 ? leaf_coarse :
                             variant == 1 ? leaf_cut : leaf_reuse;
    for (uint32_t i = 0; i < n; ++i)
        out[i] = fn(start+i);
}
