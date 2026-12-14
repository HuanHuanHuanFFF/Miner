/* Host-only discovery harness. Compile separately from the candidate source. */
#include <stdint.h>
uint32_t eik_sigmoid(uint32_t);
uint32_t eik_tanh(uint32_t);
void oracle_bulk(uint32_t start, uint32_t n, uint32_t *negative,
                 uint32_t *positive, uint32_t *half_tanh)
{
    for (uint32_t i=0;i<n;++i) {
        uint32_t w=start+i;
        negative[i]=eik_sigmoid(w|0x80000000u);
        positive[i]=eik_sigmoid(w);
        half_tanh[i]=eik_tanh(w-0x00800000u);
    }
}
