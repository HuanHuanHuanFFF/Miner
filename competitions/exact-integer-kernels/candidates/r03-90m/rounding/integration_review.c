/* Separate host review harness; links the frozen candidate and baseline objects. */
#include <stdint.h>
uint32_t eik_sigmoid(uint32_t),eik_tanh(uint32_t);
uint32_t baseline_sigmoid(uint32_t),baseline_tanh(uint32_t);
#define REVIEW(NAME,OLD,NEW,INPUT) \
uint32_t NAME(uint32_t *first,uint32_t *old_value,uint32_t *new_value) { \
uint32_t bad=0; \
for(uint32_t z=0x3e000000u;z<0x41800000u;++z) { \
uint32_t input=(INPUT),a=OLD(input),b=NEW(input); \
if(a!=b) { if(!bad) {*first=input;*old_value=a;*new_value=b;} ++bad; } \
} return bad; }
REVIEW(review_sigmoid_positive,baseline_sigmoid,eik_sigmoid,z)
REVIEW(review_sigmoid_negative,baseline_sigmoid,eik_sigmoid,z|0x80000000u)
REVIEW(review_tanh_positive,baseline_tanh,eik_tanh,z-0x00800000u)
REVIEW(review_tanh_negative,baseline_tanh,eik_tanh,(z-0x00800000u)|0x80000000u)
