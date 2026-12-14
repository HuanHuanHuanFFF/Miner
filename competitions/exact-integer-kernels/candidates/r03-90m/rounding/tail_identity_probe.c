/* Host-only full-tail identity discovery. Public parent #50 is the oracle. */
#include <stdint.h>
uint32_t eik_sigmoid(uint32_t),eik_exp(uint32_t);
uint32_t tail_identity_scan(uint32_t start,uint32_t stop,uint32_t *first_words,
                            uint32_t *sigmoid_values,uint32_t *exp_values,uint32_t capacity)
{
    uint32_t count=0;
    for(uint32_t a=start;a<stop;++a) {
        uint32_t w=a|0x80000000u,s=eik_sigmoid(w),e=eik_exp(w);
        if(s!=e) {
            if(count<capacity) {first_words[count]=w;sigmoid_values[count]=s;exp_values[count]=e;}
            ++count;
        }
    }
    return count;
}
