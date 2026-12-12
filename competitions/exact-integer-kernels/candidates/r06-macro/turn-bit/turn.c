/* Host-only integer decision procedure. All intervals are closed. */
struct query { uint32_t x,low; };
struct state {
    const struct query *items;
    uint32_t n,mask,h;
    uint32_t a,b;
    uint64_t nodes, visits, ruled, checks;
    uint32_t *tape, cap, used;
};

static uint32_t search(struct state *c,uint32_t a,uint32_t width)
{
    uint32_t half=c->h,mask=c->mask;
    uint32_t x0=c->items[0].x,b0=c->items[0].low;
    uint32_t lo=0,hi=half-1,low_id=0,high_id=0;
    c->nodes++;
    for (uint32_t i=1;i<c->n;i++) {
        uint32_t dx=c->items[i].x-x0;
        uint64_t gap=(uint64_t)dx*(width-1u);
        if (gap>=half) break;
        c->visits++;
        /* Let y=(B-B0(A)) mod M in [0,half-1]. The relative
           interval starts anywhere in [p-gap,p] modulo M. */
        uint32_t p=(c->items[i].low-b0-dx*a)&mask;
        if (p<=half && p>gap && p-gap>lo) {
            lo=p-(uint32_t)gap;
            low_id=i;
        } else if (p>=half+gap && p-half<hi+1u) {
            if (p==half) {
                /* Opposite half-circles; at gap=0 the first test
                   already excludes every y. */
                lo=half;
                low_id=i;
            } else {
                hi=p-half-1u;
                high_id=i;
            }
        }
        if (lo>hi) {
            c->ruled+=width;
            c->checks=c->checks*0x9e3779b97f4a7c15ull+(uint64_t)low_id*65536+high_id;
            if (c->used<c->cap) {
                c->tape[c->used*4]=a;
                c->tape[c->used*4+1]=width;
                c->tape[c->used*4+2]=low_id;
                c->tape[c->used*4+3]=high_id;
            }
            c->used++;
            return 0;
        }
    }
    if (width==1) {
        c->a=a;
        c->b=(b0-a*x0+lo)&mask;
        for (uint32_t i=0;i<c->n;i++)
            if (((a*c->items[i].x+c->b-c->items[i].low)&mask)>=half) return 2;
        return 1;
    }
    uint32_t left=search(c,a,width/2);
    if (left) return left;
    return search(c,a+width/2,width/2);
}

uint32_t solve(uint32_t n,uint32_t bits,const struct query *items,uint64_t *report,
               uint32_t *tape,uint32_t cap)
{
    uint32_t m=1u<<bits;
    struct state c={items,n,m-1,m/2,0,0,0,0,0,0,tape,cap,0};
    if (!n || n>=65536) return 3;
    uint32_t result=search(&c,0,m);
    report[0]=c.nodes;
    report[1]=c.visits;
    report[2]=c.ruled;
    report[3]=c.checks;
    report[4]=c.used;
    report[5]=c.a;
    report[6]=c.b;
    return result;
}
