#include <stdint.h>

uint32_t eik_sigmoid(uint32_t w);
uint32_t eik_tanh(uint32_t w);

#ifdef _WIN32
__declspec(dllexport)
#endif
void microblock_oracle(uint32_t fn, uint32_t start, uint32_t len, uint32_t *y)
{
    for (uint32_t i = 0; i < len; ++i)
        y[i] = fn ? eik_tanh(start + i) : eik_sigmoid(start + i);
}
