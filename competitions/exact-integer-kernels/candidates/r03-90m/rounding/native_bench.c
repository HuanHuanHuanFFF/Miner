/* Host-only smoke/timing harness. This is never submitted. */
#include <stdint.h>
uint32_t eik_sigmoid(uint32_t),eik_tanh(uint32_t),eik_exp(uint32_t);
uint32_t baseline_sigmoid(uint32_t),baseline_tanh(uint32_t),baseline_exp(uint32_t);
#define MAKE_BENCH(NAME,FN) \
uint32_t NAME(const uint32_t *words,uint32_t n,uint32_t repeats) { \
uint32_t sum=0; \
for (uint32_t r=0;r<repeats;++r) for (uint32_t i=0;i<n;++i) sum+=FN(words[i]); \
return sum; }
MAKE_BENCH(bench_new_sigmoid,eik_sigmoid)
MAKE_BENCH(bench_old_sigmoid,baseline_sigmoid)
MAKE_BENCH(bench_new_tanh,eik_tanh)
MAKE_BENCH(bench_old_tanh,baseline_tanh)
MAKE_BENCH(bench_new_exp,eik_exp)
MAKE_BENCH(bench_old_exp,baseline_exp)
uint32_t differential(const uint32_t *words,uint32_t n,uint32_t kind,
                      uint32_t *first_word,uint32_t *old_result,uint32_t *new_result)
{
    uint32_t differences=0;
    for (uint32_t i=0;i<n;++i) {
        uint32_t a,b;
        if(kind==0) { a=baseline_sigmoid(words[i]);b=eik_sigmoid(words[i]); }
        else if(kind==1) { a=baseline_tanh(words[i]);b=eik_tanh(words[i]); }
        else { a=baseline_exp(words[i]);b=eik_exp(words[i]); }
        if(a!=b) {
            if(!differences) { *first_word=words[i];*old_result=a;*new_result=b; }
            ++differences;
        }
    }
    return differences;
}
