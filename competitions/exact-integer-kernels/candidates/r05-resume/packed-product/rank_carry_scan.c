#include <stdint.h>
#include <stdio.h>

uint32_t ref50a_tanh(uint32_t);

int main(void)
{
    const uint32_t lo = 0x40480000u, hi = 0x40800000u;
    uint32_t previous = ref50a_tanh(lo);
    printf("%08x %08x\n", lo, previous);
    for (uint32_t w = lo + 1; w < hi; ++w) {
        uint32_t y = ref50a_tanh(w);
        if (y == previous)
            continue;
        if (y != previous + 1u)
            return 1;
        printf("%08x %08x\n", w, y);
        previous = y;
    }
    return 0;
}
