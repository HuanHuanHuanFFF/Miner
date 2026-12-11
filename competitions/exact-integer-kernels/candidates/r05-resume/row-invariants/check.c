#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>

uint32_t before_exp(uint32_t);
uint32_t after_exp(uint32_t);
uint32_t before_tanh(uint32_t);
uint32_t after_tanh(uint32_t);
uint32_t before_sigmoid(uint32_t);
uint32_t after_sigmoid(uint32_t);

int main(int argc, char **argv)
{
    if (argc == 4) {
        /* Audit driver only: isolate a sanitizer trap from one source. */
        uint32_t lo=(uint32_t)strtoul(argv[2],0,16), hi=(uint32_t)strtoul(argv[3],0,16);
        uint32_t acc=0;
        if (argv[1][0]=='a') {
            for (uint32_t w=lo; w<hi; ++w) acc ^= after_exp(w);
        } else {
            for (uint32_t w=lo; w<hi; ++w) acc ^= before_exp(w);
        }
        printf("%08" PRIx32 "\n",acc);
        return 0;
    }
    uint32_t dense=0, grid=0;
#if AUDIT_TAIL
    const uint32_t end=0x43000000u;
#else
    const uint32_t end=0x41000000u;
#endif
    for (uint32_t s=0; s<=1; ++s) {
        for (uint32_t a=0x3a800000u; a<end; ++a) {
            uint32_t w=a|(s<<31);
            uint32_t y=after_exp(w), v=before_exp(w);
            if (y != v) {
                fprintf(stderr, "exp %08" PRIx32 ": %08" PRIx32 " != %08" PRIx32 "\n",w,y,v);
                return 1;
            }
            ++dense;
        }
    }
    for (uint32_t i=0; i<65536u; ++i) {
        uint32_t w=(i<<16)|((i*0xa6517cb9u+0xa35du)&65535u);
        if (after_exp(w)!=before_exp(w) || after_tanh(w)!=before_tanh(w)
            || after_sigmoid(w)!=before_sigmoid(w)) {
            fprintf(stderr, "grid mismatch at %08" PRIx32 "\n",w);
            return 1;
        }
        grid+=3;
    }
    printf("{\"dense_exp_words\":%" PRIu32 ",\"package_grid_comparisons\":%" PRIu32
           ",\"mismatches\":0}\n",dense,grid);
    return 0;
}
