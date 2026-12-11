/* Host-only Q79 real intervals. Exponentiate once per step for all five
   positive charts. No __int128 is used by the expression under test. */
typedef unsigned __int128 big;

static big mul_delta(big a,uint64_t b)
{
    return (((a>>64)*b)+(((big)(uint64_t)a*b)>>64))>>15;
}
static uint32_t rank(big n,big d)
{
    uint32_t bias=126;
    while (n<d) { n<<=1; bias--; }
    while (n>=d+d) { d<<=1; bias++; }
    return (bias<<23)+(((uint32_t)((n<<24)/d)+1u)>>1);
}
static uint32_t oracle(uint32_t idx,big x,big y)
{
    big one=(big)1<<79;
    switch (idx) {
        case 0: return rank(x,one);
        case 1: return rank(one,x);
        case 2: return rank(x,x+one);
        case 3: return rank(one,x+one);
        default: return rank(y-one,y+one);
    }
}
uint32_t check(uint32_t w,const uint64_t *seed,uint32_t *votes,uint32_t *values)
{
    big a=((big)seed[0]<<64)+seed[1], b=a+1;
    big x=((big)seed[3]<<64)+seed[4], y=x+1;
    uint64_t d=seed[2], e=seed[5];
    for (uint32_t j=0;j<131072;j++) {
        if (a<=((big)1<<79) || b>=((big)8<<79) || a>=b ||
            x<=((big)1<<79) || y>=((big)64<<79) || x>=y) return 1;
        for (uint32_t g=0;g<5;g++) {
            uint32_t r=oracle(g,a,x);
            if (oracle(g,b,y)!=r) return 2+g;
            values[(g<<17)+j]=r;
            uint32_t z=fork_eval((w+j)|((g&1u)<<31),g>>1);
            votes[g]+=(z!=0);
            if (z && r!=z) return 7+g;
            if (g==4) {
                uint32_t t=fork_eval((w+j)|0x80000000u,2);
                if (t!=(z ? (z|0x80000000u) : 0u)) return 12;
                votes[5]+=(t!=0);
            }
        }
        a+=mul_delta(a,d);
        b+=mul_delta(b,d+1)+1;
        x+=mul_delta(x,e);
        y+=mul_delta(y,e+1)+1;
    }
    return 0u;
}
uint32_t probe(uint32_t w,uint32_t f)
{
    return fork_eval(w,f);
}
uint32_t closed(uint32_t w,uint32_t f)
{
    uint32_t r=fork_eval(w,f);
    return r ? r : f==0 ? eik_exp(w) : f==1 ? eik_sigmoid(w) : eik_tanh(w);
}
