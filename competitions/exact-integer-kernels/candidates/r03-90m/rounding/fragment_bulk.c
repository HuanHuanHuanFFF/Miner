/* Host-only differential driver, not part of a competition candidate. */
#include <stdint.h>
#include "shared_tail_quartic.c"
void fragment_bulk(uint32_t start,uint32_t n,uint32_t *p,uint32_t *one_p,uint32_t *one_2p)
{
    for (uint32_t i=0;i<n;++i) {
        uint32_t w=start+i;
        p[i]=rounding_tail_approx(w,0);
        one_p[i]=rounding_tail_approx(w,1);
        one_2p[i]=rounding_tail_approx(w,2);
    }
}
