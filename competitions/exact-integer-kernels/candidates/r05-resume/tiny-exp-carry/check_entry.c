#include <inttypes.h>
#include <stdio.h>

uint32_t parent_exp(uint32_t);
uint32_t parent_tanh(uint32_t);
uint32_t parent_sigmoid(uint32_t);
uint32_t test_exp(uint32_t);
uint32_t test_tanh(uint32_t);
uint32_t test_sigmoid(uint32_t);

int main(void)
{
    uint32_t dense = 0, grid = 0;
    for (uint32_t sign=0; sign<=1; ++sign) {
        uint32_t s = sign << 31;
        /* Covers every changed word, neighboring binades and existing
         * near-zero branches on both selectors. */
        for (uint32_t m=0x32800000u; m<0x37000000u; ++m) {
            uint32_t w=m|s;
            if (test_exp(w) != parent_exp(w)) {
                fprintf(stderr, "exp integration mismatch at %08" PRIx32 "\n", w);
                return 1;
            }
            ++dense;
        }
    }
    for (uint32_t j=0; j<65536u; ++j) {
        uint32_t w=(j<<16)|((j*0x277c5e93u+0x4163bf31u)&65535u);
        if (test_exp(w)!=parent_exp(w) || test_tanh(w)!=parent_tanh(w) ||
            test_sigmoid(w)!=parent_sigmoid(w)) {
            fprintf(stderr, "package grid mismatch at %08" PRIx32 "\n", w);
            return 1;
        }
        grid += 3;
    }
    printf("{\"dense_exp\":%" PRIu32 ",\"grid\":%" PRIu32 ",\"mismatch\":0}\n",dense,grid);
    return 0;
}
