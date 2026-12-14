/* Diagnostic only: minimum greedy contiguous affine envelopes of correctly
 * rounded output words. An affine predictor for integer words yi can be
 * correct only if its value belongs to [yi-1/2,yi+1/2] at every point.
 * For each i<j, its slope must belong to
 * [(yj-yi-1)/(j-i),(yj-yi+1)/(j-i)]. All arithmetic below is exact. */
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

uint32_t baseline_exp(uint32_t w);

int main(int argc,char **argv)
{
    uint32_t start=argc>1?(uint32_t)strtoul(argv[1],0,0):0xbf800000u;
    uint32_t count=argc>2?(uint32_t)strtoul(argv[2],0,0):0x01000000u;
    FILE *raw=argc>3?fopen(argv[3],"wb"):NULL;
    uint32_t *values=(uint32_t *)malloc(1048576u*sizeof(uint32_t));
    if (!values || (argc>3 && !raw)) return 2;
    uint32_t length=0,segments=0,maxlen=0,minlen=UINT32_MAX;
    uint32_t histogram[32]={0};
    uint64_t pairs=0;
    int64_t ln=0,un=0;
    uint32_t ld=1,ud=1;
    clock_t begin=clock();
    for (uint32_t pos=0;pos<count;++pos) {
        uint32_t y=baseline_exp(start+pos);
        int failed=0;
        int64_t next_ln=ln,next_un=un;
        uint32_t next_ld=ld,next_ud=ud;
        for (uint32_t i=0;i<length;++i) {
            int64_t diff=(int64_t)y-(int64_t)values[i];
            uint32_t d=length-i;
            int64_t cand_l=diff-1,cand_u=diff+1;
            if (length==1 && i==0) {
                next_ln=cand_l;next_ld=d;next_un=cand_u;next_ud=d;
            } else {
                if (cand_l*next_ld>next_ln*d) { next_ln=cand_l;next_ld=d; }
                if (cand_u*next_ud<next_un*d) { next_un=cand_u;next_ud=d; }
            }
            ++pairs;
            if (next_ln*next_ud>next_un*next_ld) { failed=1;break; }
        }
        if (failed) {
            if (raw) {
                uint32_t record[4]={start+pos-length,length,values[0],values[length-1]};
                if (fwrite(record,sizeof(record),1,raw)!=1) return 3;
            }
            ++segments;
            if (length>maxlen) maxlen=length;
            if (length<minlen) minlen=length;
            uint32_t bin=0;for(uint32_t q=length;q>1;q>>=1)++bin;
            ++histogram[bin];
            length=0;ln=un=0;ld=ud=1;
        } else { ln=next_ln;ld=next_ld;un=next_un;ud=next_ud; }
        if (length>=1048576u) { fprintf(stderr,"cell exceeded buffer at %08x\n",start+pos);return 4; }
        values[length++]=y;
    }
    if (length) {
        if (raw) { uint32_t record[4]={start+count-length,length,values[0],values[length-1]};
            if (fwrite(record,sizeof(record),1,raw)!=1) return 3; }
        ++segments;if(length>maxlen)maxlen=length;if(length<minlen)minlen=length;
        uint32_t bin=0;for(uint32_t q=length;q>1;q>>=1)++bin;++histogram[bin];
    }
    if(raw)fclose(raw);free(values);
    printf("start=%08x count=%u segments=%u min_length=%u max_length=%u pairs=%" PRIu64 " seconds=%.6f\n",start,count,segments,minlen,maxlen,pairs,(double)(clock()-begin)/CLOCKS_PER_SEC);
    printf("optimistic_table_bytes_4=%" PRIu64 " table_bytes_8=%" PRIu64 "\n",(uint64_t)segments*4,(uint64_t)segments*8);
    for(uint32_t i=0;i<32;++i)if(histogram[i])printf("length_bin_2pow=%u cells=%u\n",i,histogram[i]);
    return 0;
}
