/* Research harness only. Tests all-input rounding-strip feasibility with
 * fixed signed-dyadic curvature. Exact __int128 arithmetic is used ONLY in
 * the host proof search, never proposed as legal target arithmetic.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <inttypes.h>
#include <time.h>
typedef __int128 Wide;
typedef struct {int64_t x;Wide y;} Pt;
typedef struct {Wide n;int64_t d,i,j;} Slope;
typedef struct {int64_t n,d;} Bound;
static Pt lower[65536],upper[65536];
static uint32_t values[65536];
static unsigned nl,nu;
static Slope low,high;
static int cmp(Slope a,Slope b) {Wide z=a.n*b.d-b.n*a.d;return(z>0)-(z<0);}
static int bcmp(Bound a,Bound b) {Wide z=(Wide)a.n*b.d-(Wide)b.n*a.d;return(z>0)-(z<0);}
static Wide cross(Pt a,Pt b,Pt c) {return(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);}
static Slope slope(Pt p,Pt q) {return(Slope){q.y-p.y,q.x-p.x,p.x,q.x};}
static Slope tangent(Pt*h,unsigned n,Pt q,int maximum) {
    unsigned l=0,r=n-1;
    while(l<r){unsigned m=(l+r)/2;int c=cmp(slope(h[m],q),slope(h[m+1],q));if(maximum?c<0:c>0)l=m+1;else r=m;}
    return slope(h[l],q);
}
static int fixed(unsigned n,int sign,unsigned q) {
    Wide scale=(Wide)1<<q;
    nl=nu=1;lower[0]=upper[0]=(Pt){0,0};
    low=(Slope){-((Wide)1<<110),1,0,0};high=(Slope){(Wide)1<<110,1,0,0};
    for(unsigned i=1;i<n;++i){
        Pt p={(int64_t)i,((Wide)(int64_t)values[i]-(int64_t)values[0])*scale-(Wide)sign*i*i};
        Slope l=tangent(lower,nl,(Pt){p.x,p.y-scale},1),u=tangent(upper,nu,(Pt){p.x,p.y+scale},0);
        if(cmp(l,low)>0)low=l;if(cmp(u,high)<0)high=u;
        if(cmp(low,high)>0)return 0;
        while(nl>=2&&cross(lower[nl-2],lower[nl-1],p)<=0)--nl;
        while(nu>=2&&cross(upper[nu-2],upper[nu-1],p)>=0)--nu;
        lower[nl++]=upper[nu++]=p;
    }
    return 1;
}
static Bound obstruction(int64_t *direction) {
    int64_t dl=low.j-low.i,du=high.j-high.i;
    int64_t yl=(int64_t)values[low.j]-values[low.i]-1;
    int64_t yu=(int64_t)values[high.j]-values[high.i]+1;
    int64_t b=yl*du-yu*dl;
    int64_t c=low.i+low.j-high.i-high.j;
    *direction=(c>0)-(c<0);
    Bound r={b,dl*du*c};if(r.d<0){r.n=-r.n;r.d=-r.d;}
    return r;
}
static int in_bounds(int numerator,unsigned q,Bound lo,Bound hi){
    Wide left=(Wide)numerator*lo.d-(Wide)lo.n*((Wide)1<<q);
    Wide right=(Wide)numerator*hi.d-(Wide)hi.n*((Wide)1<<q);
    return left>=0&&right<=0;
}
static void wide_print(FILE*f,Wide n){
    char digits[64];unsigned used=0;if(n<0){fputc('-',f);n=-n;}
    do{digits[used++]=(char)('0'+n%10);n/=10;}while(n);
    while(used)fputc(digits[--used],f);
}
static unsigned signed_digit_weight(unsigned n){
    unsigned result=0;
    while(n){if(n&1u){++result;if((n&3u)==1u)--n;else ++n;}n>>=1;}
    return result;
}
static void witness(FILE*f,uint32_t word,int sign,unsigned q,Bound r,int64_t direction){
    fprintf(f,"%08"PRIx32",%d,%u,%"PRId64",%"PRId64",%"PRId64",%"PRId64",%"PRIu32",%"PRIu32",%"PRIu32",%"PRIu32",%"PRId64",%"PRId64",%"PRId64"\n",word,sign,q,low.i,low.j,high.i,high.j,values[low.i],values[low.j],values[high.i],values[high.j],r.n,r.d,direction);
}
int main(int argc,char**argv){
    if(argc!=6&&argc!=7){fputs("usage: fixed_curvature DATA START_WORD CELL_BITS OUTCSV SUMMARYCSV [MAX_NUMERATOR_POPCOUNT]\n",stderr);return 2;}
    FILE*data=fopen(argv[1],"rb"),*out=fopen(argv[4],"w"),*summary=fopen(argv[5],"w");if(!data||!out||!summary)return 3;
    uint32_t word=(uint32_t)strtoul(argv[2],0,0);unsigned bits=(unsigned)atoi(argv[3]),n=1u<<bits;if(bits>16)return 4;
    int requested=argc==7?atoi(argv[6]):1;if(!requested||requested>3||requested< -3)return 7;
    unsigned signed_digits=requested<0,ones=(unsigned)(signed_digits?-requested:requested);
    int numerators[32769];unsigned numerator_count=1;numerators[0]=0;
    for(int candidate=1;candidate<65536;candidate+=2){
        unsigned weight=signed_digits?signed_digit_weight((unsigned)candidate):(unsigned)__builtin_popcount((unsigned)candidate);
        if(weight<=ones)numerators[numerator_count++]=candidate;
    }
    fprintf(out,"word,sign,q,li,lj,ui,uj,yli,ylj,yui,yuj,bound_num,bound_den,direction\n");
    fprintf(summary,"word,verdict,sign,q,tests,lower_num,lower_den,upper_num,upper_den,feasible_slope_num,feasible_slope_den\n");
    unsigned cells=0,passes=0,zeros=0,tests=0,max_tests=0;clock_t begin=clock();
    while(fread(values,4,n,data)==n){
        unsigned h=(n>>1)-1;
        int64_t second=(int64_t)values[0]+values[2*h]-2*(int64_t)values[h];
        Bound amin={second-2,2*(int64_t)h*h},amax={second+2,2*(int64_t)h*h};
        unsigned local=0;int found=0,chosen_sign=0;unsigned chosen_q=0;
        for(unsigned choice=0;choice<numerator_count;++choice){
          int numerator=numerators[choice];
          for(unsigned iter=0;iter<(numerator?132u:1u);++iter){
            int s=numerator?((iter&1)?numerator:-numerator):0;unsigned q=numerator?iter/2:0;
            if(!in_bounds(s,q,amin,amax))continue;
            ++local;++tests;
            if(fixed(n,s,q)){found=1;chosen_sign=s;chosen_q=q;goto finished_cell;}
            int64_t direction;Bound r=obstruction(&direction);witness(out,word,s,q,r,direction);
            if(direction==0){amin=(Bound){1,1};amax=(Bound){0,1};goto finished_cell;}
            if(direction>0&&bcmp(r,amin)>0)amin=r;
            if(direction<0&&bcmp(r,amax)<0)amax=r;
            if(bcmp(amin,amax)>0)goto finished_cell;
          }
        }
        finished_cell:
        /* |A|>=1 is excluded by the 3-point interval in every present core
         * cell. If zero fails, its nonzero rational obstruction has magnitude
         * >=1/(2*n^3). Numerators are odd and <2^16; q>65 implies |A|<2^-50,
         * so no untested exponent can restore feasibility for n<=65536.
         * The search is complete for the requested numerator-popcount family.
         */
        if(bcmp(amin,(Bound){-1,1})<=0||bcmp(amax,(Bound){1,1})>=0){fputs("unsupported large curvature\n",stderr);return 5;}
        if(local>max_tests)max_tests=local;if(found){++passes;if(!chosen_sign)++zeros;}
        fprintf(summary,"%08"PRIx32",%s,%d,%u,%u,%"PRId64",%"PRId64",%"PRId64",%"PRId64",",word,found?"FEASIBLE_CLOSED_STRIPS":"NO_DYADIC_CURVATURE",chosen_sign,chosen_q,local,amin.n,amin.d,amax.n,amax.d);
        wide_print(summary,found?low.n:0);fprintf(summary,",%"PRId64"\n",found?low.d:1);
        ++cells;word+=n;
    }
    fclose(data);fclose(out);fclose(summary);
    printf("{\"cells\":%u,\"cell_bits\":%u,\"numerator_popcount_limit\":%u,\"signed_digits\":%u,\"feasible_signed_dyadic\":%u,\"feasible_zero\":%u,\"infeasible_all_signed_dyadic\":%u,\"full_cell_hull_trials\":%u,\"maximum_trials_per_cell\":%u,\"cpu_seconds\":%.6f}\n",cells,bits,ones,signed_digits,passes,zeros,cells-passes,tests,max_tests,(double)(clock()-begin)/CLOCKS_PER_SEC);
    return 0;
}
