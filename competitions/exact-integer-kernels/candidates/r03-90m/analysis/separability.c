#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>

uint32_t baseline_exp(uint32_t);
uint32_t baseline_sigmoid(uint32_t);
uint32_t baseline_tanh(uint32_t);

static void scan(const char *name, uint32_t (*function)(uint32_t),
                 uint32_t start, uint32_t end, uint32_t sign)
{
    for (unsigned bits = 12; bits <= 18; ++bits) {
        uint32_t step = UINT32_C(1) << bits;
        uint32_t half = (step >> 1) - 1u;
        for (uint32_t offset = start; offset < end; offset += step) {
            uint32_t word = offset | sign;
            uint32_t left = function(word);
            uint32_t mid = function(word + half);
            uint32_t right = function(word + 2u * half);
            /* Use only strips with a fixed output ULP throughout the cell. */
            if ((left >> 23) != (mid >> 23) || (mid >> 23) != (right >> 23))
                continue;
            int32_t slope = (int32_t)right - (int32_t)left;
            int32_t curvature = (int32_t)left + (int32_t)right - 2 * (int32_t)mid;
            if (slope != 0)
                printf("%s,%u,0x%08" PRIx32 ",%u,%" PRId32 ",%" PRId32 "\n",
                       name, bits, word, left >> 23, slope, curvature);
        }
    }
}

int main(void)
{
    puts("function,bits,word,output_exponent,slope,curvature");
    scan("exp-negative", baseline_exp, 0x3e000000u, 0x41000000u, 0x80000000u);
    scan("sigmoid-negative", baseline_sigmoid, 0x3e000000u, 0x41800000u, 0x80000000u);
    scan("sigmoid-positive", baseline_sigmoid, 0x3e000000u, 0x41800000u, 0u);
    scan("tanh-positive", baseline_tanh, 0x3e000000u, 0x41000000u, 0u);
    return 0;
}
