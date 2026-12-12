/* Host-only second oracle. Decreasing q=exp(-x) or exp(-2x), no
   product split. The binade for the two ratios is fixed below 1/2,
   or found by positive integer comparisons. */
typedef unsigned __int128 wide;
static uint32_t direct(uint32_t g,wide q)
{
    wide one=(wide)1<<79;
    wide n=g==2 ? one-q : q;
    wide d=g ? one+q : one;
    uint32_t bias=126;
    while (n<d) {
        n*=2;
        bias--;
    }
    /* floor((n/d)*2^23 + 1/2), avoiding a pre-truncated midpoint */
    return (bias<<23)+(uint32_t)(((n<<24)+d)/(2*d));
}
static wide substep(wide q,uint64_t delta)
{
    wide low=(q&0xffffffffu)*delta;
    wide top=(q>>32)*delta;
    return (top+(low>>32))>>47;
}
uint32_t second(uint32_t g,uint32_t high,uint64_t low,uint64_t d,uint32_t *out)
{
    wide a=((wide)high<<64)+low,b=a+1;
    for (uint32_t i=0;i<131072u;i++) {
        if (!a || b>=((wide)1<<79) || a>=b) return 1;
        out[i]=direct(g,a);
        if (out[i]!=direct(g,b)) return 2;
        a-=substep(a,d+1)+1;
        b-=substep(b,d);
    }
    return 0;
}
