/* Exact-c reference check of every transition and domain-entry threshold.
 * Monotonicity then settles all words between consecutive transitions.
 * This is not a complete official gate of a three-function submission.
 */
#include <stdint.h>
#include <stdio.h>
#include <inttypes.h>
#include <string.h>
#include <time.h>
uint32_t template_sigmoid(uint32_t);
uint32_t template_tanh(uint32_t);
int main(int argc,char**argv) {
    if(argc!=2)return 2;
    FILE*f=fopen(argv[1],"r");if(!f)return 3;
    char name[16],header[128];fgets(header,sizeof header,f);
    uint32_t k,w,lo,hi;unsigned n=0;
    clock_t start=clock();
    while(fscanf(f,"%15[^,],%"SCNu32",%"SCNx32",%"SCNx32",%"SCNx32"\n",name,&k,&w,&lo,&hi)==5) {
        uint32_t a,b;
        if(!strcmp(name,"sigmoid")) {a=template_sigmoid(w-1);b=template_sigmoid(w);}
        else if(!strcmp(name,"tanh")) {a=template_tanh(w-1);b=template_tanh(w);}
        else return 4;
        if(a!=lo||b!=hi) {printf("FAIL %s k=%"PRIu32" w=%08"PRIx32" below=%08"PRIx32" wanted=%08"PRIx32" at=%08"PRIx32" wanted=%08"PRIx32"\n",name,k,w,a,lo,b,hi);return 1;}
        ++n;
    }
    fclose(f);
    printf("{\"thresholds_checked\":%u,\"exact_c_evaluations\":%u,\"status\":\"PASS\",\"cpu_seconds\":%.6f}\n",n,2*n,(double)(clock()-start)/CLOCKS_PER_SEC);
    return 0;
}
