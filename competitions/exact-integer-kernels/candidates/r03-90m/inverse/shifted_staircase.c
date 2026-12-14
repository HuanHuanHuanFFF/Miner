/* Bounded host synthesis: (u+A)*((B-u)>>s), with centered first operand.
 * Target candidates would require all signed32 product/addition bounds below.
 */
#define main curvature_unused_main
#include "fixed_curvature.c"
#undef main
static int64_t hval(unsigned u,unsigned s,unsigned r){
    return u<=r?0:-(int64_t)((u-r+(1u<<s)-1)>>s);
}
static int fit(unsigned n,unsigned q,unsigned s,unsigned r,int64_t a,unsigned samples){
    Wide scale=(Wide)1<<q;nl=nu=1;lower[0]=upper[0]=(Pt){0,0};
    low=(Slope){-((Wide)1<<110),1,0,0};high=(Slope){(Wide)1<<110,1,0,0};
    for(unsigned j=1;j<samples;++j){
        unsigned u=samples==n?j:(unsigned)(((uint64_t)(n-1)*j)/(samples-1));
        int64_t h=hval(u,s,r);Pt p={u,((Wide)(int64_t)values[u]-values[0])*scale-((Wide)u+a)*h};
        Slope l=tangent(lower,nl,(Pt){p.x,p.y-scale},1),v=tangent(upper,nu,(Pt){p.x,p.y+scale},0);
        if(cmp(l,low)>0)low=l;if(cmp(v,high)<0)high=v;if(cmp(low,high)>0)return 0;
        while(nl>=2&&cross(lower[nl-2],lower[nl-1],p)<=0)--nl;
        while(nu>=2&&cross(upper[nu-2],upper[nu-1],p)>=0)--nu;
        lower[nl++]=upper[nu++]=p;
    }return 1;
}
static int64_t ceildiv(int64_t a,int64_t b){int64_t q=a/b,r=a%b;return q+(r>0);}
static int64_t floordiv(int64_t a,int64_t b){int64_t q=a/b,r=a%b;return q-(r<0);}
static int cut(unsigned q,unsigned s,unsigned r,int64_t*alo,int64_t*ahi){
    int64_t li=low.i,lj=low.j,ui=high.i,uj=high.j,dl=lj-li,du=uj-ui,Q=(int64_t)1<<q;
    int64_t hl=hval((unsigned)li,s,r),hr=hval((unsigned)lj,s,r),hu=hval((unsigned)ui,s,r),hv=hval((unsigned)uj,s,r);
    int64_t bl=Q*((int64_t)values[lj]-values[li]-1)-(lj*hr-li*hl);
    int64_t bu=Q*((int64_t)values[uj]-values[ui]+1)-(uj*hv-ui*hu);
    int64_t b=bl*du-bu*dl,c=(hr-hl)*du-(hv-hu)*dl;
    if(!c)return 0;
    if(c>0){int64_t z=ceildiv(b,c);if(z>*alo)*alo=z;}
    else{int64_t z=floordiv(-b,-c);if(z<*ahi)*ahi=z;}
    return 1;
}
static int integer_fit(unsigned n,unsigned q,unsigned s,unsigned r,int64_t a,FILE*out,uint32_t word){
    int64_t Q=(int64_t)1<<q,P=(int64_t)1<<s;
    int64_t first=ceildiv((int64_t)low.n,low.d),last=floordiv((int64_t)high.n,high.d);
    for(int64_t k=first;k<=last&&k<first+32;++k){
        int64_t B=k*P+r;if(B<n-1||B>UINT32_MAX)continue;
        int64_t cmin=INT64_MIN,cmax=INT64_MAX;
        for(unsigned u=0;u<n;++u){
            int64_t z=((int64_t)values[u]-values[0])*Q-((int64_t)u+a)*hval(u,s,r)-k*u;
            if(z-Q/2>cmin)cmin=z-Q/2;if(z+Q/2-1<cmax)cmax=z+Q/2-1;
        }
        if(cmin>cmax)continue;
        int64_t ct=(cmin+cmax)/2-a*k+Q/2,extra=floordiv(ct,Q),C=ct-extra*Q;
        uint32_t base=(uint32_t)((int64_t)values[0]+extra);int64_t pmin=INT64_MAX,pmax=INT64_MIN;
        for(uint32_t u=0;u<n;++u){
            int64_t product=((int64_t)u+a)*((B-u)>>s),sum=product+C;
            if(product<INT32_MIN||product>INT32_MAX||sum<INT32_MIN||sum>INT32_MAX)goto reject;
            if(base+(uint32_t)(sum>>q)!=values[u])goto reject;
            if(product<pmin)pmin=product;if(product>pmax)pmax=product;
        }
        fprintf(out,"%08"PRIx32",%u,%u,%u,%"PRId64",%"PRId64",%"PRId64",%"PRIu32",%"PRId64",%"PRId64"\n",word,q,s,r,a,B,C,base,pmin,pmax);return 1;
        reject:;
    }return 0;
}
int main(int argc,char**argv){
    if(argc!=5)return 2;FILE*f=fopen(argv[1],"rb"),*out=fopen(argv[3],"w"),*proof=fopen(argv[4],"w");if(!f||!out||!proof)return 3;
    unsigned cell=(unsigned)strtoul(argv[2],0,0),n=16384;if(fseek(f,(long)(cell*n*4),SEEK_SET)||fread(values,4,n,f)!=n)return 4;
    uint64_t configs=0,tests=0,excluded=0,unresolved=0,success=0;clock_t start=clock();
    fprintf(out,"word,q,s,r,A,B,C,base,product_min,product_max\n");
    fprintf(proof,"q,s,r,A,stage,li,lj,ui,uj\n");
    for(unsigned q=16;q<=20;++q)for(unsigned s=6;s<=10;++s)for(unsigned r=0;r<(1u<<s);++r){
        ++configs;int64_t alo=-16384,ahi=16384;int done=0;
        while(alo<=ahi){
            int64_t a=alo+(ahi-alo)/2;++tests;unsigned stage=9;
            if(fit(n,q,s,r,a,9)){stage=33;if(fit(n,q,s,r,a,33)){stage=129;if(fit(n,q,s,r,a,129)){stage=n;if(fit(n,q,s,r,a,n)){
                if(integer_fit(n,q,s,r,a,out,0x3f000000+cell*n)){++success;done=2;}else{++unresolved;done=1;}break;
            }}}}
            fprintf(proof,"%u,%u,%u,%"PRId64",%u,%"PRId64",%"PRId64",%"PRId64",%"PRId64"\n",q,s,r,a,stage,low.i,low.j,high.i,high.j);
            if(!cut(q,s,r,&alo,&ahi)){alo=1;ahi=0;}
        }
        if(!done)++excluded;
        if(success)goto finished;
    }
    finished:fclose(f);fclose(out);fclose(proof);
    printf("{\"cell\":%u,\"configurations\":%"PRIu64",\"parameter_trials\":%"PRIu64",\"excluded\":%"PRIu64",\"real_feasible_but_integer_unresolved\":%"PRIu64",\"complete_signed32_fits\":%"PRIu64",\"cpu_seconds\":%.6f}\n",cell,configs,tests,excluded,unresolved,success,(double)(clock()-start)/CLOCKS_PER_SEC);return 0;
}
