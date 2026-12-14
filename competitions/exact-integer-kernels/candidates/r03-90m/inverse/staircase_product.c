/* Host synthesis probe, NOT a submission. Reuses the exact slope hull.
 * Candidate shape: base + ((u*((B-u)>>s)+C)>>q), all target products32-bit.
 */
#define main curvature_unused_main
#include "fixed_curvature.c"
#undef main
static int stair(unsigned n,unsigned q,unsigned s,unsigned r,unsigned samples){
    Wide scale=(Wide)1<<q;unsigned period=1u<<s;
    nl=nu=1;lower[0]=upper[0]=(Pt){0,0};
    low=(Slope){-((Wide)1<<110),1,0,0};high=(Slope){(Wide)1<<110,1,0,0};
    for(unsigned j=1;j<samples;++j){
        unsigned u=samples==n?j:(unsigned)(((uint64_t)(n-1)*j)/(samples-1));
        int64_t h=u<=r?0:-(int64_t)u*((u-r+period-1)>>s);
        Pt p={u,((Wide)(int64_t)values[u]-values[0])*scale-h};
        Slope l=tangent(lower,nl,(Pt){p.x,p.y-scale},1),v=tangent(upper,nu,(Pt){p.x,p.y+scale},0);
        if(cmp(l,low)>0)low=l;if(cmp(v,high)<0)high=v;if(cmp(low,high)>0)return 0;
        while(nl>=2&&cross(lower[nl-2],lower[nl-1],p)<=0)--nl;
        while(nu>=2&&cross(upper[nu-2],upper[nu-1],p)>=0)--nu;
        lower[nl++]=upper[nu++]=p;
    }
    return 1;
}
static int materialize(unsigned n,unsigned q,unsigned s,unsigned r,FILE*out,uint32_t word){
    int64_t scale=(int64_t)1<<q,period=(int64_t)1<<s;
    int64_t first=(int64_t)((low.n+low.d-1)/low.d),last=(int64_t)(high.n/high.d);
    for(int64_t k=first;k<=last&&k<first+16;++k){
        int64_t B=k*period+r;if(B<n-1||B>UINT32_MAX)continue;
        int64_t cmin=INT64_MIN,cmax=INT64_MAX;
        for(unsigned u=0;u<n;++u){
            int64_t h=u<=r?0:-(int64_t)u*((u-r+(unsigned)period-1)>>s);
            int64_t z=((int64_t)values[u]-values[0])*scale-h-k*u;
            if(z-scale/2>cmin)cmin=z-scale/2;if(z+scale/2-1<cmax)cmax=z+scale/2-1;
        }
        if(cmin>cmax)continue;
        int64_t ct=(cmin+cmax)/2+scale/2;
        int64_t extra=ct/scale;if(ct<0&&ct%scale)--extra;
        uint32_t C=(uint32_t)(ct-extra*scale),base=(uint32_t)((int64_t)values[0]+extra);
        uint64_t maximum=0;
        for(uint32_t u=0;u<n;++u){
            uint64_t product=(uint64_t)u*((B-u)>>s);
            if(product+C>UINT32_MAX)goto reject;
            if(base+(uint32_t)((product+C)>>q)!=values[u])goto reject;
            if(product+C>maximum)maximum=product+C;
        }
        fprintf(out,"%08"PRIx32",%u,%u,%u,%"PRId64",%"PRIu32",%"PRIu32",%"PRIu64"\n",word,q,s,r,B,C,base,maximum);
        return 1;
        reject:;
    }
    return 0;
}
static void rejection(FILE*f,uint32_t word,unsigned q,unsigned s,unsigned r,unsigned stage){
    if(f)fprintf(f,"%08"PRIx32",%u,%u,%u,%u,%"PRId64",%"PRId64",%"PRId64",%"PRId64"\n",word,q,s,r,stage,low.i,low.j,high.i,high.j);
}
int main(int argc,char**argv){
    if(argc!=4&&argc!=5)return 2;FILE*f=fopen(argv[1],"rb"),*out=fopen(argv[2],"w"),*proof=argc==5?fopen(argv[4],"w"):0;if(!f||!out||(argc==5&&!proof))return 3;
    unsigned stride=(unsigned)atoi(argv[3]),n=16384,cell=0,cells=0,found=0;
    uint64_t trials=0,pass9=0,pass33=0,pass129=0,passall=0;clock_t begin=clock();
    fprintf(out,"word,q,s,r,B,C,base,max_uint32_numerator\n");
    if(proof)fprintf(proof,"word,q,s,r,stage,li,lj,ui,uj\n");
    while(fread(values,4,n,f)==n){
        if(cell++%stride)continue;++cells;unsigned done=0;
        for(unsigned q=16;q<=20&&!done;++q)for(unsigned s=6;s<=12&&!done;++s)for(unsigned r=0;r<(1u<<s);++r){
            ++trials;if(!stair(n,q,s,r,9)){rejection(proof,0x3f000000+(cell-1)*n,q,s,r,9);continue;}++pass9;
            if(!stair(n,q,s,r,33)){rejection(proof,0x3f000000+(cell-1)*n,q,s,r,33);continue;}++pass33;
            if(!stair(n,q,s,r,129)){rejection(proof,0x3f000000+(cell-1)*n,q,s,r,129);continue;}++pass129;
            if(!stair(n,q,s,r,n)){rejection(proof,0x3f000000+(cell-1)*n,q,s,r,n);continue;}++passall;
            if(materialize(n,q,s,r,out,0x3f000000+(cell-1)*n)){++found;done=1;break;}
        }
    }
    fclose(f);fclose(out);if(proof)fclose(proof);
    printf("{\"sampled_cells\":%u,\"sample_stride\":%u,\"fitted_32bit_cells\":%u,\"trials\":%"PRIu64",\"pass9\":%"PRIu64",\"pass33\":%"PRIu64",\"pass129\":%"PRIu64",\"pass_all_inputs\":%"PRIu64",\"cpu_seconds\":%.6f}\n",cells,stride,found,trials,pass9,pass33,pass129,passall,(double)(clock()-begin)/CLOCKS_PER_SEC);
    return 0;
}
