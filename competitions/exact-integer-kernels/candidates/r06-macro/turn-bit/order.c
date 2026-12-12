/* A host-only certificate search. Work in twice the natural unit. */
#include <stdlib.h>
#define MOD ((int64_t)1<<33)
struct vertex { int64_t y; uint32_t j; };
struct sweep {
    const uint32_t *pts;
    uint32_t n, k, need;
    uint64_t work, fail, count, cap;
    uint32_t *tape;
};
static int by_y(const void *a,const void *b)
{
    const struct vertex *p=a,*q=b;
    return p->y>q->y ? 1 : p->y<q->y ? -1 : (p->j>q->j)-(p->j<q->j);
}
static uint32_t cert(struct sweep *s,uint64_t first,uint64_t last)
{
    const uint32_t *t=s->pts;
    uint64_t mid=first+last+1;
    int64_t h=(int64_t)(last-first+1);
    struct vertex order[256];
    uint32_t ids[10];
    uint32_t n=s->n;
    s->work++;
    /* Ignore wide groups whose very first opposite pair cannot be kept
       in order. Failure to find a witness only triggers subdivision. */
    for (uint32_t size=16;size<=256 && size<=n;size*=2) {
        for (uint32_t j=0;j<size;j++) {
            uint32_t x=t[3*j]-t[0];
            uint32_t u=s->k==32u?0u:t[3*j+2]<<s->k;
            order[j].y=(mid*x+2ull*u)&(MOD-1);
            order[j].j=j;
        }
        qsort(order,size,sizeof(order[0]),by_y);
        /* Seek a stable alternating subsequence around the circle. */
        for (uint32_t start=0;start<size;start++) {
            uint32_t used=1,prev=start;
            int64_t y=order[start].y;
            uint32_t j=order[start].j;
            ids[0]=j;
            for (uint32_t a=start+1;a<size;a++) {
                uint32_t i=order[a].j,v=order[prev].j;
                if (t[3*i+1]==t[3*v+1]) continue;
                int64_t dx=llabs((int64_t)t[3*i]-t[3*v]);
                if (order[a].y-order[prev].y<h*dx) continue;
                if (used+1==s->need) {
                    int64_t closing=llabs((int64_t)t[3*i]-t[3*j]);
                    if (y+MOD-order[a].y<h*closing) continue;
                    ids[used]=i;
                    if (s->count<s->cap) {
                        uint32_t *out=s->tape+(s->need+2)*s->count;
                        out[0]=(uint32_t)first;
                        out[1]=(uint32_t)last;
                        for (uint32_t r=0;r<s->need;r++) out[r+2]=ids[r];
                    }
                    s->count++;
                    return 1;
                }
                ids[used++]=i;
                prev=a;
            }
        }
        if (h*(int64_t)(t[3*(size-1)]-t[0])>=MOD) break;
    }
    if (first==last) {
        s->fail=first;
        return 0;
    }
    return cert(s,first,mid/2-1) && cert(s,mid/2,last);
}
uint32_t certify(const uint32_t *pts,uint32_t n,uint32_t k,uint32_t need,uint32_t cap,
                 uint32_t *tape,uint64_t *stats)
{
    struct sweep s={pts,n,k,need,0,0,0,cap,tape};
    uint32_t done=cert(&s,0,0xffffffffu);
    stats[0]=s.work; stats[1]=s.count; stats[2]=s.fail;
    return done;
}
