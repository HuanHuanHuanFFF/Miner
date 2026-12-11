/* Host-only checks and actual reference fallback for the two-argument probe. */
#include <stdint.h>

extern const uint32_t output_log[1024];
uint32_t exp_with_prefix(uint32_t, uint32_t);
uint32_t exp_without_guard(uint32_t, uint32_t);
uint32_t eik_exp(uint32_t);

uint32_t closed_exp(uint32_t w, uint32_t prefix)
{
    uint32_t r = exp_with_prefix(w,prefix);
    return r > 1 ? r : eik_exp(w);
}

static uint32_t unkey(uint32_t k)
{
    return k >> 31 ? k ^ UINT32_C(0x80000000) : ~k;
}

uint32_t sweep_model(uint32_t p, uint32_t lo, uint32_t hi, uint32_t *out, uint32_t *fail)
{
    int64_t n = (int64_t)(p/1024)-127;
    uint32_t j = p%1024;
    int64_t anchor = n*INT64_C(1488522236) + output_log[j];
    for (uint32_t k = lo; k < hi; ++k) {
        uint32_t w = unkey(k);
        unsigned exp = (w>>23)&255;
        if (exp < 122 || exp >= 130)
            return 2;
        int64_t x = ((int64_t)(w&0x7fffff) + (1<<23)) * (INT64_C(1)<<(exp-119));
        if (w>>31) x = -x;
        int64_t r = x-anchor+2;
        if (r < 0 || r > 2097156)
            return 3;
        int64_t square = (r/64)*(r/64);
        int64_t upper = (1024+j)*(r+square/1048576+2)+131072;
        if (upper > INT64_C(2147631104))
            return 4;
        uint32_t expect = upper%262144<16384 ? 1u : (uint32_t)((int64_t)p*8192+upper/262144);
        uint32_t y = exp_with_prefix(w,p);
        if (y != expect) {
            fail[0]=w; fail[1]=p; fail[2]=y; fail[3]=expect;
            return 1;
        }
        ++out[0];
        if (y == 1) ++out[1];
        else if (y == (p+1)*8192) {
            ++out[2];
            if (j==1023) ++out[3];
        }
        if ((uint32_t)r > out[4]) out[4]=(uint32_t)r;
        if ((uint32_t)upper > out[5]) out[5]=(uint32_t)upper;
    }
    return 0;
}

uint32_t sweep_exact(uint32_t p, uint32_t lo, uint32_t hi, uint32_t *out)
{
    for (uint32_t k = lo; k < hi; ++k) {
        uint32_t w = unkey(k), fast = exp_with_prefix(w,p);
        uint32_t want = eik_exp(w), got = closed_exp(w,p);
        if (got != want || (fast > 1 && fast != want)) {
            out[7]=w; out[8]=got; out[9]=want; out[10]=fast;
            return 1;
        }
        ++out[0];
        if (fast==1) {
            ++out[1];
            uint32_t guess = exp_without_guard(w,p);
            if (guess != want) {
                if (guess != want+1)
                    return 2;
                if (out[2]++ == 0) {
                    out[3]=w; out[4]=guess; out[5]=want;
                }
            }
        }
    }
    return 0;
}
