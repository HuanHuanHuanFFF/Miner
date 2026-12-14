#include <stdint.h>

uint32_t baseline_exp(uint32_t);
uint32_t baseline_sigmoid(uint32_t);
uint32_t baseline_tanh(uint32_t);

#ifdef _WIN32
__declspec(dllexport)
#endif
void sequence_oracle(uint32_t kind, uint32_t first, uint32_t count, uint32_t *outputs)
{
    for (uint32_t offset = 0; offset < count; ++offset) {
        uint32_t word = first + offset;
        if (kind == 0u)
            outputs[offset] = baseline_sigmoid(word);
        else if (kind == 1u)
            outputs[offset] = baseline_tanh(word);
        else
            outputs[offset] = 0x7fffffffu - baseline_exp(word | 0x80000000u);
    }
}
