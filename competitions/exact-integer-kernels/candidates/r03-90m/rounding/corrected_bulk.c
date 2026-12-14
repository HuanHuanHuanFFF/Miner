/* Host-only discovery/confirmation driver, not a candidate. */
#include <stdint.h>
#include "shared_tail_corrected.c"
void corrected_bulk(uint32_t start,uint32_t n,uint32_t *a,uint32_t *b,uint32_t *c)
{
    for (uint32_t i=0;i<n;++i) {
        a[i]=rounding_tail_corrected(start+i,0);
        b[i]=rounding_tail_corrected(start+i,1);
        c[i]=rounding_tail_corrected(start+i,2);
    }
}
uint32_t ambiguity_bulk(uint32_t start,uint32_t n,uint32_t *out_words,uint32_t *out_outputs,uint8_t *out_kinds)
{
    uint32_t count=0;
    for (uint32_t i=0;i<n;++i) {
        for (uint32_t kind=0;kind<3;++kind) {
            uint32_t d;
            uint64_t v=rounding_tail_numerator(start+i,kind,&d);
            if (rounding_tail_ambiguous(v,kind)) {
                out_words[count]=start+i;
                out_kinds[count]=(uint8_t)kind;
                out_outputs[count]=rounding_dyadic(v,d);
                ++count;
            }
        }
    }
    return count;
}
