/* Host-only exhaustive accepted-domain differential against public #50. */
#include <assert.h>
#include <inttypes.h>
#include <stdio.h>
#include EIK_R04_PROBE

uint32_t parent_sigmoid(uint32_t w);
uint32_t parent_tanh(uint32_t w);

int main(void)
{
    assert((-3 >> 1) == -2);
    uint32_t sigmoid_accept = 0, sigmoid_wrong = 0, sigmoid_first = 0;
    uint32_t tanh_accept = 0, tanh_wrong = 0, tanh_first = 0;
    for (uint32_t u = 0; u < 0x01700000u; ++u) {
        uint32_t w = 0x3f900000u + u;
        uint32_t out = eik_r04_sigmoid_fast(w);
        if (out) {
            ++sigmoid_accept;
            if (out != parent_sigmoid(w) && sigmoid_wrong++ == 0) sigmoid_first = w;
        }
        for (uint32_t sign = 0; sign < 2; ++sign) {
            w = (0x3f100000u + u) | (sign << 31);
            out = eik_r04_tanh_fast(w);
            if (out) {
                ++tanh_accept;
                if (out != parent_tanh(w) && tanh_wrong++ == 0) tanh_first = w;
            }
        }
    }
    printf("{\"sigmoid_domain\":24117248,\"tanh_domain\":48234496,"
           "\"sigmoid_accepts\":%" PRIu32 ",\"sigmoid_wrong\":%" PRIu32 ",\"sigmoid_first\":\"%08" PRIx32 "\","
           "\"tanh_accepts\":%" PRIu32 ",\"tanh_wrong\":%" PRIu32 ",\"tanh_first\":\"%08" PRIx32 "\"}\n",
           sigmoid_accept, sigmoid_wrong, sigmoid_first, tanh_accept, tanh_wrong, tanh_first);
    return sigmoid_wrong != 0 || tanh_wrong != 0;
}
