/* Independent linear scan of certificates. No convex hulls or slope search.
 * Checks one feasible real line for every row and two contradictory pairwise
 * inequalities proving the next word cannot belong to that affine piece.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <inttypes.h>
#include <limits.h>
uint32_t eik_sigmoid(uint32_t);
uint32_t eik_tanh(uint32_t);
uint32_t eik_exp(uint32_t);
static uint32_t val(int fn,uint32_t w) {
    return fn==0?eik_sigmoid(w):fn==1?eik_tanh(w):eik_exp(w);
}
int main(int argc,char **argv) {
    if(argc!=3)return 2;
    int fn=atoi(argv[1]);FILE*f=fopen(argv[2],"r");if(!f)return 3;
    char header[512];fgets(header,sizeof header,f);
    uint32_t start,end,n,previous=0;unsigned rows=0;uint64_t words=0;
    int64_t ln,ld,un,ud,li,lj,ui,uj;
    while(fscanf(f,"%" SCNx32 ",%" SCNx32 ",%" SCNu32 ",%" SCNd64 ",%" SCNd64 ",%" SCNd64 ",%" SCNd64 ",%" SCNd64 ",%" SCNd64 ",%" SCNd64 ",%" SCNd64 "\n",&start,&end,&n,&ln,&ld,&un,&ud,&li,&lj,&ui,&uj)==11) {
        if(n!=end-start || (rows&&start!=previous) || ld<=0 || ud<=0) return 4;
        int64_t blo=INT64_MIN,bhi=INT64_MAX;
        for(uint32_t w=start;w<end;++w) {
            int64_t z=2*(int64_t)val(fn,w)*ld-2*ln*(int64_t)(w-start);
            int64_t low=z-ld,high=z+ld;
            if(low>blo)blo=low;if(high<bhi)bhi=high;
        }
        if(blo>bhi) {fprintf(stderr,"infeasible row %u\n",rows);return 5;}
        if(li>=0) {
            if(li<start||li>lj||lj>end||ui<start||ui>uj||uj>end)return 6;
            int64_t a=(int64_t)val(fn,(uint32_t)lj)-val(fn,(uint32_t)li)-1;
            int64_t b=lj-li;
            int64_t c=(int64_t)val(fn,(uint32_t)uj)-val(fn,(uint32_t)ui)+1;
            int64_t d=uj-ui;
            if(!b||!d||a*d<=c*b) {fprintf(stderr,"invalid contradiction row %u\n",rows);return 7;}
        }
        previous=end;++rows;words+=n;
    }
    fclose(f);
    printf("{\"function\":%d,\"rows_verified\":%u,\"words_verified\":%" PRIu64 ",\"status\":\"PASS\"}\n",fn,rows,words);
    return 0;
}
