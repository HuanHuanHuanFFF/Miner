/* Offline geometry only. This file is NOT part of any target C leaf. */
#include <stdint.h>
#include <stdlib.h>

typedef struct { int64_t t, y; } Point;
typedef struct { int64_t n, d, i, j; } Slope;

static int64_t cross(Point a, Point b, Point c)
{
    return (b.t-a.t)*(c.y-a.y)-(b.y-a.y)*(c.t-a.t);
}

static Slope join(Point a, Point b)
{
    Slope s={b.y-a.y,b.t-a.t,a.t,b.t};
    return s;
}

static int cmp(Slope a,Slope b)
{
    int64_t x=a.n*b.d, y=b.n*a.d;
    return (x>y)-(x<y);
}

static Slope maximum(const Point *a,size_t n,Point p)
{
    size_t l=0,h=n-1;
    while(l<h) {
        size_t j=(l+h)/2;
        if(cmp(join(a[j],p),join(a[j+1],p))<0) l=j+1;
        else h=j;
    }
    return join(a[l],p);
}

static void append(Point *a,size_t *n,Point p)
{
    while(*n>=2 && cross(a[*n-2],a[*n-1],p)<=0) --*n;
    a[(*n)++]=p;
}

static int test_box(uint32_t n,const uint32_t *rank,uint32_t Q,
                    uint32_t alpha,uint32_t beta,
                    const int64_t *given_l,const int64_t *given_h,
                    int64_t *out,int start)
{
    /* For the nested case L_t=ceil((Q*r_t-beta)/t),
     * H_t=floor((Q*(r_t+1)-1-alpha)/t)+1. The upper strip is open.
     * All nested offsets <=32767, all raw numerator magnitudes <=2^32.
     * Integrated-strip builder has the same offline signed headroom check.
     * Cross products fit int64_t (<2^51).
     */
    Point *h=malloc((size_t)2*n*sizeof *h);
    if(!h) return -1;
    Point *u=h+n;
    size_t nl=0,nu=0;
    Slope low={-(INT64_C(1)<<40),1,0,0}, high={INT64_C(1)<<40,1,0,0};
    for(uint32_t t=(uint32_t)start;t<n;++t) {
        int64_t L,H;
        if(given_l) { L=given_l[t]; H=given_h[t]; }
        else {
            int64_t lo=(int64_t)rank[t]*Q-beta;
            int64_t hi=(int64_t)(rank[t]+1u)*Q-1-alpha;
            L=(lo>=0?lo+t-1:lo)/t;
            H=hi/t+1;
        }
        if(L>=H) {
            out[0]=t;
            free(h);
            return 0;
        }
        Point a={t,L}, b={t,-H}, c={t,H}, d={t,-L};
        if(nl) {
            Slope x=maximum(h,nl,a), y=maximum(u,nu,b);
            y.n=-y.n;
            if(cmp(x,low)>0)low=x;
            if(cmp(y,high)<0)high=y;
            if(cmp(low,high)>=0) {
                out[0]=low.i; out[1]=low.j; out[2]=high.i; out[3]=high.j;
                free(h);
                return 1;
            }
        }
        append(h,&nl,c);append(u,&nu,d);
    }
    out[0]=low.n;out[1]=low.d;out[2]=high.n;out[3]=high.d;
    out[4]=low.i;out[5]=low.j;out[6]=high.i;out[7]=high.j;
    free(h);
    return 2;
}

int staircase_box(uint32_t n,const uint32_t *rank,uint32_t Q,
                  uint32_t phase_lo,uint32_t phase_hi,int64_t *out)
{
    return test_box(n,rank,Q,phase_lo,phase_hi,0,0,out,1);
}

int given_box(uint32_t n,const int64_t *lo,const int64_t *hi,int64_t *out)
{
    return test_box(n,0,0,0,0,lo,hi,out,0);
}
