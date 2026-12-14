/* Research host harness, not a submission. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <inttypes.h>
#include <time.h>
uint32_t eik_sigmoid(uint32_t);
uint32_t eik_tanh(uint32_t);
uint32_t inverse_sigmoid(uint32_t);
uint32_t inverse_tanh(uint32_t);
int main(int argc,char**argv) {
    if(argc!=4)return 2;
    unsigned fun=(unsigned)atoi(argv[1]);
    uint32_t lo=(uint32_t)strtoul(argv[2],0,0),hi=(uint32_t)strtoul(argv[3],0,0);
    clock_t start=clock();
    for(uint32_t w=lo;w<=hi;++w) {
        uint32_t expected=fun?eik_tanh(w):eik_sigmoid(w);
        uint32_t actual=fun?inverse_tanh(w):inverse_sigmoid(w);
        if(expected!=actual) {printf("FAIL %08"PRIx32" %08"PRIx32" %08"PRIx32"\n",w,expected,actual);return 1;}
    }
    printf("{\"function\":%u,\"lo_word\":\"%08"PRIx32"\",\"hi_word\":\"%08"PRIx32"\",\"words\":%"PRIu32",\"status\":\"PASS\",\"cpu_seconds\":%.6f}\n",fun,lo,hi,hi-lo+1,(double)(clock()-start)/CLOCKS_PER_SEC);
    return 0;
}
