/* Host verifier, not part of the kernel. */
#include <stdint.h>

uint32_t eik_sigmoid(uint32_t);
uint32_t eik_tanh(uint32_t);
uint32_t eik_exp(uint32_t);

void read_ranks(uint32_t which, uint32_t start, uint32_t n, uint32_t *out)
{
    uint32_t (*fn)(uint32_t) = which < 2 ? eik_sigmoid :
                             which == 2 ? eik_tanh : eik_exp;
    /* Opposite monotonicity for negative sigmoid/exp. Work with unsigned
       ascending ranks in the interval tree; recover outputs by subtracting. */
    const unsigned rev = which == 1 || which == 4;
    const uint32_t bias = which == 1 ? 0x3f800000u : 0x7f800000u;
    for (uint32_t i = 0; i < n; ++i) {
        uint32_t v = fn(start + i);
        out[i] = rev ? bias - v : v;
    }
}

#ifdef CHECK_KERNEL
uint32_t quotient_sigmoid(uint32_t);

/* An out-of-domain result is not a legal EIK output; this is not a wrapper. */
uint32_t verify_kernel(uint32_t start, uint32_t n, const uint32_t *out)
{
    for (uint32_t i = 0; i < n; ++i)
        if (quotient_sigmoid(start + i) != out[i])
            return i;
    return n;
}
#endif
