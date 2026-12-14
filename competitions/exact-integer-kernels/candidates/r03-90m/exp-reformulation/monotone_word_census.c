/* Exact output-cardinality discriminator for one table value combined only
 * with clz/ctz/popcount. Those integer primitives have at most 65 results. */
#include <stdint.h>
#include <stdio.h>
uint32_t baseline_exp(uint32_t);
int main(void)
{
    uint32_t start=0xbf800000u,n=0x01000000u;
    uint32_t previous=baseline_exp(start),first=previous;
    uint32_t bad=0,minstep=0xffffffffu,maxstep=0,hist[16]={0};
    for(uint32_t i=1;i<n;++i){
        uint32_t value=baseline_exp(start+i);
        if(value>=previous)++bad;
        uint32_t step=previous-value;
        if(step<minstep)minstep=step;if(step>maxstep)maxstep=step;
        if(step<16)++hist[step];previous=value;
    }
    printf("words=%u first_output=%08x last_output=%08x nondecreasing_pairs=%u min_step=%u max_step=%u\n",n,first,previous,bad,minstep,maxstep);
    for(unsigned i=0;i<16;++i)if(hist[i])printf("output_word_drop=%u count=%u\n",i,hist[i]);
    printf("minimum_rows_if_33_results_per_row=%u minimum_rows_if_65_results_per_row=%u\n",(n+32)/33,(n+64)/65);
    return bad?1:0;
}
