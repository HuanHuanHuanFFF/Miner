#include <stdint.h>
#include "shared_tail_u32.c"
void u32_bulk(uint32_t start,uint32_t n,uint32_t *a,uint32_t *b,uint32_t *c)
{
    for (uint32_t i=0;i<n;++i) {
        a[i]=rounding_tail_u32(start+i,0u);
        b[i]=rounding_tail_u32(start+i,1u);
        c[i]=rounding_tail_u32(start+i,2u);
    }
}
