#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>

#define LO 0x33000000u
#define HI 0x36800000u
#define OUT 0xffffffffu
uint32_t parent_exp(uint32_t);
uint32_t exact_exp(uint32_t);

static int same(uint32_t w, uint32_t want)
{
    uint32_t got = eik_exp(w);
    if (got == want) return 1;
    fprintf(stderr, "%08" PRIx32 ": %08" PRIx32 " != %08" PRIx32 "\n", w, got, want);
    return 0;
}

int main(void)
{
    for (uint32_t sign=0; sign<=1; ++sign) {
        uint32_t s = sign << 31;
        if (!same(s|(LO-1u),OUT) || !same(s|HI,OUT) ||
            !same(s|0x7f800000u,OUT) || !same(s|0x7f800123u,OUT)) return 1;
        for (uint32_t m=LO; m<HI; ++m) {
            uint32_t w=m|s;
            if (!same(w,parent_exp(w))) return 1;
        }
    }
    uint32_t count=0, w;
    while (scanf("%" SCNx32, &w) == 1) {
        if (!same(w,exact_exp(w))) return 1;
        ++count;
    }
    printf("{\"parent_matches\":117440512,\"exact_c_matches\":%" PRIu32
           ",\"out_of_scope_cases\":8,\"mismatch\":0}\n",count);
    return 0;
}
