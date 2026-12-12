/* Host oracle. e^-z is never normalized, and both ratios have the same denominator. */
typedef unsigned __int128 wide;

static wide down(wide q,uint64_t step)
{
    return (((q>>64)*step)+(((wide)(uint64_t)q*step)>>64))>>15;
}
static uint32_t word(wide x,uint32_t tan)
{
    wide m=(wide)1<<79;
    wide n=tan ? m-x : m;
    return 0x3e800000u+(uint32_t)((((n<<25)/(m+x))+1)>>1);
}

uint32_t check(uint32_t w,uint32_t hi,uint64_t lo,uint64_t delta,
               uint32_t *truth,uint32_t *joint)
{
    wide a=((wide)hi<<64)|lo,b=a+1;
    for (uint32_t j=0;j<131072;j++) {
        if (!a || b<=a || 3*b>=((wide)1<<79)) return 1;
        uint32_t u=w+j,v=u-8388608;
        uint32_t y=word(a,0),t=word(a,1);
        if (y!=word(b,0) || t!=word(b,1)) return 2;
        truth[j]=y;
        truth[131072+j]=t;
        uint32_t s=twin(u,0),r=twin(v,1),n=twin(v|0x80000000u,1);
        if ((s>1 && s!=y) || (r>1 && r!=t)) return 3;
        if (n!=(r>1?(r|0x80000000u):r)) return 4;
        if (!s!=!r) return 5;
        uint32_t kind=!s ? 0 : 1+(s>1)+2*(r>1);
        joint[kind]++;
        a-=down(a,delta+1)+1;
        b-=down(b,delta);
    }
    return 0;
}
uint32_t test(uint32_t w,uint32_t tan) { return twin(w,tan); }
uint32_t closed(uint32_t w,uint32_t tan) {
    uint32_t v=twin(w,tan);
    return v>1?v:tan?eik_tanh(w):eik_sigmoid(w);
}
