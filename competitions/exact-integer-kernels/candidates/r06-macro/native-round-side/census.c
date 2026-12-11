/* Host evidence collection only; these calls are not a native-side producer. */
#include <stdint.h>

uint32_t eik_tanh(uint32_t w);
uint32_t eik_sigmoid(uint32_t w);

void exact_common_z(uint32_t start, uint32_t n, uint32_t *out)
{
    for (uint32_t i=0; i<n; ++i) {
        const uint32_t z=start+i;   /* Predeclared normal magnitude spans. */
        out[3*i+0]=eik_tanh(z-UINT32_C(0x00800000));
        out[3*i+1]=eik_sigmoid(z);
        out[3*i+2]=eik_sigmoid(z|UINT32_C(0x80000000));
    }
}
