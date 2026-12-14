/* Offline research data export; not a submission. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <inttypes.h>
uint32_t eik_sigmoid(uint32_t);
uint32_t eik_tanh(uint32_t);
uint32_t eik_exp(uint32_t);
int main(int argc,char**argv) {
    if(argc!=5)return 2;
    unsigned fn=(unsigned)atoi(argv[1]);
    uint32_t lo=(uint32_t)strtoul(argv[2],0,0),hi=(uint32_t)strtoul(argv[3],0,0);
    FILE*f=fopen(argv[4],"wb");if(!f)return 3;
    uint32_t data[4096];unsigned n=0;
    for(uint32_t w=lo;w<hi;++w) {
        data[n++]=fn==0?eik_sigmoid(w):fn==1?eik_tanh(w):fn==2?eik_exp(w|0x80000000u):eik_sigmoid(w|0x80000000u);
        if(n==4096) {if(fwrite(data,sizeof data,1,f)!=1)return 4;n=0;}
    }
    if(n && fwrite(data,4*n,1,f)!=1)return 5;
    fclose(f);printf("{\"function\":%u,\"lo\":\"%08"PRIx32"\",\"hi\":\"%08"PRIx32"\",\"words\":%"PRIu32"}\n",fn,lo,hi,hi-lo);
    return 0;
}
