/* Research harness, NOT a submission. Enumerates exact #50 output words and
 * greedily partitions them into the longest feasible rounded affine runs.
 * Feasibility allows arbitrary real slope/intercept and CLOSED rounding
 * intervals: the piece count is therefore a lower bound for conventional
 * digital-line tables, including finite integer coefficients/ties-to-even.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <inttypes.h>
#include <time.h>

uint32_t eik_sigmoid(uint32_t);
uint32_t eik_tanh(uint32_t);
uint32_t eik_exp(uint32_t);

typedef struct { int64_t x,y; } Point;
typedef struct { int64_t n,d,i,j; } Ratio;
static Point lower[65536], upper[65536];
static unsigned nl,nu;
static Ratio al,au;

static int cmp(Ratio a, Ratio b) {
    int64_t c=a.n*b.d-b.n*a.d;
    return (c>0)-(c<0);
}
static int64_t cross(Point a,Point b,Point c) {
    return (b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);
}
static Ratio ratio(Point p,Point q) {
    return (Ratio){q.y-p.y,q.x-p.x,p.x,q.x};
}
static Ratio tangent(Point *h,unsigned n,Point q,int maximum) {
    unsigned l=0,r=n-1;
    while(l<r) {
        unsigned m=(l+r)/2;
        int c=cmp(ratio(h[m],q),ratio(h[m+1],q));
        if(maximum ? c<0 : c>0) l=m+1; else r=m;
    }
    return ratio(h[l],q);
}
static void start(Point p) {
    lower[0]=upper[0]=p; nl=nu=1;
    al=(Ratio){-INT64_C(2147483648),1};
    au=(Ratio){INT64_C(2147483648),1};
}
static int push(Point p) {
    Ratio l=tangent(lower,nl,(Point){p.x,p.y-1},1);
    Ratio u=tangent(upper,nu,(Point){p.x,p.y+1},0);
    if(cmp(l,al)>0) al=l;
    if(cmp(u,au)<0) au=u;
    if(cmp(al,au)>0) return 0;
    while(nl>=2 && cross(lower[nl-2],lower[nl-1],p)<=0) --nl;
    while(nu>=2 && cross(upper[nu-2],upper[nu-1],p)>=0) --nu;
    if(nl==65536 || nu==65536) { fputs("hull capacity\n",stderr); exit(3); }
    lower[nl++]=upper[nu++]=p;
    return 1;
}
static void selftest(void) {
    uint32_t st=1779033703;
    for(unsigned k=0;k<10000;++k) {
        Point p[64]; Ratio a={-INT64_C(2147483648),1},b={INT64_C(2147483648),1};
        p[0]=(Point){0,0}; start(p[0]);
        for(unsigned j=1;j<64;++j) {
            st^=st<<13; st^=st>>17; st^=st<<5;
            if(k%3==0) p[j]=(Point){j,p[j-1].y+((st>>29)&7)};
            else if(k%3==1) p[j]=(Point){j,(j*(int64_t)(k%107)+((st>>30)&3))/31};
            else p[j]=(Point){j,((int64_t)j*j*(k%19)+k%7)/103};
            for(unsigned i=0;i<j;++i) {
                Ratio l={p[j].y-p[i].y-1,j-i},u={p[j].y-p[i].y+1,j-i};
                if(cmp(l,a)>0)a=l;
                if(cmp(u,b)<0)b=u;
            }
            int want=cmp(a,b)<=0,got=push(p[j]);
            if(want!=got || cmp(a,al) || cmp(b,au)) {fprintf(stderr,"SELFTEST FAIL %u %u\n",k,j);exit(4);}
            if(!got)break;
        }
    }
}
int main(int argc,char **argv) {
    if(argc!=5) {fprintf(stderr,"usage: digital_lines FUNCTION START_WORD END_WORD CSV\n");return 2;}
    selftest();
    int fun=atoi(argv[1]);
    uint32_t lo=(uint32_t)strtoul(argv[2],0,0),hi=(uint32_t)strtoul(argv[3],0,0);
    FILE *f=fopen(argv[4],"w");if(!f)return 5;
    fprintf(f,"start_word,end_word,words,lower_num,lower_den,upper_num,upper_den,fail_lower_i,fail_lower_j,fail_upper_i,fail_upper_j\n");
    uint32_t beg=lo,count=0,min=UINT32_MAX,max=0; uint64_t total=0;
    clock_t t=clock();
    Ratio lastl={0,1},lastu={0,1};
    for(uint32_t w=lo;w<hi;++w) {
        uint32_t y=fun==0?eik_sigmoid(w):fun==1?eik_tanh(w):eik_exp(w);
        Point p={(int64_t)w-lo,y};
        if(w==beg) {start(p);continue;}
        lastl=al;lastu=au;
        if(push(p))continue;
        uint32_t n=w-beg;
        fprintf(f,"%08" PRIx32 ",%08" PRIx32 ",%" PRIu32 ",%" PRId64 ",%" PRId64 ",%" PRId64 ",%" PRId64 ",%" PRId64 ",%" PRId64 ",%" PRId64 ",%" PRId64 "\n",beg,w,n,lastl.n,lastl.d,lastu.n,lastu.d,al.i+lo,al.j+lo,au.i+lo,au.j+lo);
        if(n<min)min=n;if(n>max)max=n;total+=n;++count;beg=w;start(p);
    }
    uint32_t n=hi-beg;
    fprintf(f,"%08" PRIx32 ",%08" PRIx32 ",%" PRIu32 ",%" PRId64 ",%" PRId64 ",%" PRId64 ",%" PRId64 ",-1,-1,-1,-1\n",beg,hi,n,al.n,al.d,au.n,au.d);
    if(n<min)min=n;if(n>max)max=n;total+=n;++count;
    fclose(f);
    printf("{\"function\":%d,\"lo\":\"%08" PRIx32 "\",\"hi\":\"%08" PRIx32 "\",\"words\":%" PRIu64 ",\"pieces\":%u,\"min_length\":%u,\"max_length\":%u,\"mean_length\":%.8f,\"cpu_seconds\":%.6f,\"selftest_random_sequences\":10000}\n",fun,lo,hi,total,count,min,max,(double)total/count,(double)(clock()-t)/CLOCKS_PER_SEC);
    return 0;
}
