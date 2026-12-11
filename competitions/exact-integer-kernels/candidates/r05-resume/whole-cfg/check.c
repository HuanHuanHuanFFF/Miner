#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#define PROTO(prefix) \
    uint32_t prefix##_sigmoid(uint32_t); \
    uint32_t prefix##_tanh(uint32_t); \
    uint32_t prefix##_exp(uint32_t)
PROTO(base);
PROTO(prune);
PROTO(cfg);

static uint64_t comparisons[3];

static void equal(uint32_t got, uint32_t want, uint32_t w, unsigned fn, const char *variant)
{
    if (got==want)
        return;
    fprintf(stderr,"%s function %u at %08x: %08x != %08x\n",variant,fn,w,got,want);
    exit(1);
}

#define CHECK_FN(fn, i, w) do { \
    uint32_t y=base_##fn(w); \
    equal(prune_##fn(w),y,w,i,"prune"); \
    equal(cfg_##fn(w),y,w,i,"outlined"); \
    comparisons[i]+=2; \
} while (0)

static void all(uint32_t w)
{
    CHECK_FN(sigmoid,0,w);
    CHECK_FN(tanh,1,w);
    CHECK_FN(exp,2,w);
}

int main(void)
{
    fputs("all signed exponents / four exact offsets per input slice\n",stderr);
    for (uint32_t e=0; e<512u; ++e)
        for (uint32_t j=0; j<4096u; ++j) {
            const uint32_t a=(e<<23)|(j<<11);
            all(a);
            all(a|1u);
            all(a|2047u);
            all(a|(512u+((257u*j+37u*e)&1023u)));
        }

    fputs("integer neighborhoods of source thresholds, both signs\n",stderr);
    static const uint32_t around[]={
        0x33000000u,0x33800000u,0x34000000u,0x39b89ba2u,0x3a689000u,
        0x3a7ff000u,0x3b800000u,0x3d800000u,0x3e800000u,0x3f000000u,
        0x3f800000u,0x3ff80000u,0x407ff000u,0x40800000u,0x40fff000u,
        0x41102cb4u,0x41580000u,0x418aa123u,0x41b17218u,0x41e496ccu,
        0x42aeac4eu,0x42b17218u,0x42cdbf37u,0x42cff1b5u,0x7f800000u,
    };
    for (unsigned i=0;i<sizeof around/sizeof around[0];++i)
        for (uint32_t q=around[i]-8192u;q<=around[i]+8192u;++q) {
            all(q);
            all(q|0x80000000u);
        }

    fputs("dense typical-domain bins for all three functions, both signs\n",stderr);
    for (uint32_t w=0x3f000000u; w<0x40800000u; ++w) {
        all(w);
        all(w|0x80000000u);
    }

    fputs("dense exp kink and exp/sigmoid deep negative bins\n",stderr);
    for (uint32_t w=0xbe800001u; w<=0xc0800000u; ++w)
        CHECK_FN(exp,2,w);
    for (uint32_t w=0xc0fff001u; w<0xc2d00000u; ++w) {
        CHECK_FN(sigmoid,0,w);
        CHECK_FN(exp,2,w);
    }

    fputs("dense complete Inf/NaN exponent, both signs\n",stderr);
    for (uint32_t f=0; f<(1u<<23); ++f) {
        all(0x7f800000u|f);
        all(0xff800000u|f);
    }

    printf("{\"sigmoid\":%llu,\"tanh\":%llu,\"exp\":%llu,\"total\":%llu}\n",
           (unsigned long long)comparisons[0],(unsigned long long)comparisons[1],
           (unsigned long long)comparisons[2],
           (unsigned long long)(comparisons[0]+comparisons[1]+comparisons[2]));
    return 0;
}
