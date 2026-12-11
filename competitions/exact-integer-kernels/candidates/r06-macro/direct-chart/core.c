/* Development body. Prepend the generated bank.inc as bytes. Not a submission. */
#define DC_LO 0x3d000000u
#define DC_SPAN 0x04000000u
#define DC_CUT 0x3f61a1b4u
#define DC_MANT 0x7fffffu
#define DC_SIGN 0x80000000u
#define DC_Q 0x40000000u
#define DC_RAD 6u
#define DC_NO 0xffffffffu

typedef struct { uint32_t p, y, shift, t; } Phase;
typedef struct { uint64_t n,d; } Pair;

static int32_t frombits(uint32_t v)
{
    int32_t s=(int32_t)(v>>31);
    return (int32_t)(v&~DC_SIGN)-s*2147483647-s;
}

static uint32_t asr(uint32_t v, uint32_t k)
{
    return ((v^DC_SIGN)>>k)-(DC_SIGN>>k);
}

static uint32_t mp21(uint32_t a, uint32_t b)
{
    return (uint32_t)((uint64_t)((int64_t)frombits(a)*frombits(b))>>21);
}

static uint32_t base_bias(uint32_t bin) /* (e_base+12) by input binade */
{
    return (0x06998765u>>(4u*bin))&15u;
}

static Phase phase(uint32_t z)
{
    if (z-DC_LO>=DC_SPAN) return (Phase){DC_NO,0,0,0};
    uint32_t bin=(z>>23)-122u;
    uint32_t x=((z&DC_MANT)|0x800000u)<<bin;
    uint32_t t=z<DC_CUT;
    uint32_t j=(x>>22)-1u-t;
    uint32_t u=(x&0x3fffffu)-0x200000u;
    uint32_t a=rows[j][0], b=rows[j][1], c=rows[j][2];
    uint32_t c1=b&0xfffffffu, c2=asr(c,14), c3=asr(c<<18,18);
    if (!t) c1=0u-c1;
    uint32_t y=a+mp21(c1+mp21(c2+mp21(c3,u),u),u);
    uint32_t l=y-DC_RAD,h=y+DC_RAD,e=b>>28;
    uint32_t shift=42u-e, step=6u;
    if (l<DC_Q) {
        if (h>=DC_Q) return (Phase){DC_NO,y,shift,t};
        --e;
        --step;
    } else if (h>=2u*DC_Q) {
        if (l<2u*DC_Q) return (Phase){DC_NO,y,shift,t};
        ++e;
        ++step;
    }
    if ((l>>step)!=(h>>step)) return (Phase){DC_NO,y,shift,t};
    uint32_t m=l>>step;
    uint32_t p=((e-base_bias(bin))<<29)|((m-0x1000000u)<<5);
    return (Phase){p,y,shift,t};
}

static uint32_t increasing(uint32_t t, uint32_t f)
{
    return ((t?26u:5u)>>f)&1u;
}

static Pair ratio(uint32_t m,uint32_t s,uint32_t t,uint32_t f)
{
    uint64_t b=(uint64_t)1<<s;
    if (t) {
        if (f==0u) return (Pair){b-m,b+m};
        return (Pair){b+m,b-m};
    }
    if (f==1u) return (Pair){b,m};
    if (f==2u) return (Pair){m,b+m};
    if (f==3u) return (Pair){b,b+m};
    return (Pair){b-m,b+m};
}

static uint32_t norm31(uint64_t g,uint32_t k)
{
    if (k>=31u) return (uint32_t)(g>>(k-31u));
    return (uint32_t)g<<(31u-k);
}

static uint32_t update(uint32_t v,uint32_t z)
{
    uint32_t t=(uint32_t)(((uint64_t)v*z)>>32);
    return (uint32_t)(((uint64_t)z*(DC_SIGN-t))>>30);
}

/* The lower p25 endpoint uses the limit in the increasing-A direction.
   This is NOT ordinary binary32 ties-to-even at the artificial endpoint. */
static uint32_t initial(uint32_t p,uint32_t z,uint32_t t,uint32_t f)
{
    uint32_t e=(p>>29)+base_bias((z>>23)-122u),m=((p>>5)&0xffffffu)+0x1000000u;
    uint32_t s=36u-e;
    if (t && f>=2u) {
        if (f==4u) return ((e+114u)<<23)+((m+1u)>>1);
        uint32_t k=s-(f==2u?24u:23u);
        uint32_t v=(m+(1u<<(k-1u)))>>k;
        return f==2u?0x3f000000u-v:0x3f000000u+v;
    }
    if (!t && f==0u) return ((e+114u)<<23)+((m+1u)>>1);

    Pair a=ratio(m,s,t,f);
    int32_t ey;
    uint32_t de;
    if (t) {
        if (f==0u) {
            ey=-2+(int32_t)((2*a.n)>=a.d); de=s;
        } else {
            ey=(int32_t)(a.n>=2*a.d); de=s-1u;
        }
    } else if (f==1u) {
        ey=(int32_t)s-25; de=24u; /* also for 1/A at its exact power-of-two upper end */
    } else {
        de=s;
        if (f==2u) ey=24-(int32_t)s-(int32_t)(((uint64_t)m<<(s-24u))<a.d);
        else if (f==3u) ey=-1;
        else ey=-2+(int32_t)((2*a.n)>=a.d);
    }
    if (ey>=0) { a.d<<=(uint32_t)ey; de+=(uint32_t)ey; }
    else a.n<<=(uint32_t)(-ey);
    uint32_t v=norm31(a.d,de),x=norm31(a.n-a.d,de);
    uint32_t r=(uint32_t)recip[(v>>24)-128u]<<16;
    r=update(v,update(v,r));
    uint32_t k=0x800000u+(uint32_t)((((uint64_t)x*r)+((uint64_t)1<<38))>>39);
    uint64_t a2=a.n<<24, mk=a.d*(2u*k);
    uint32_t inc=increasing(t,f);
    k+=(a2>mk+a.d || (a2==mk+a.d && inc));
    k-=(a2<mk-a.d || (a2==mk-a.d && !inc));
    return ((uint32_t)(ey+126)<<23)+k;
}

static uint32_t select_side(Phase p,uint32_t t,uint32_t f,uint32_t anchor)
{
    if ((t && f>=2u) || (!t && f==0u)) return 0u;
    uint32_t inc=increasing(t,f);
    uint32_t w=anchor-(inc^1u);
    uint32_t s=151u-(w>>23), odd=2u*((w&DC_MANT)|0x800000u)+1u;
    Pair l=ratio(p.y-DC_RAD,p.shift,t,f), h=ratio(p.y+DC_RAD,p.shift,t,f);
    /* The two modular determinants have true signed magnitudes below 2^63.
       The exact midpoint separates anchor and its next word in direction inc. */
    uint64_t dl=(l.n<<s)-l.d*odd, dh=(h.n<<s)-h.d*odd;
    if (dl==0u || dh==0u || ((dl^dh)>>63)) return DC_NO;
    return inc^(uint32_t)(dl>>63);
}

static uint32_t result(Phase p,uint32_t z,uint32_t f)
{
    if (p.p==DC_NO) return 0;
    uint32_t a=initial(p.p,z,p.t,f);
    uint32_t side=select_side(p,p.t,f,a);
    if (side==DC_NO) return 0;
    return increasing(p.t,f)?a+side:a-side;
}

/* Raw entries, rejection marker = 0. These are not proper only-3-symbol entries. */
uint32_t dc_exp(uint32_t w)
{
    uint32_t z=w&~DC_SIGN;
    return result(phase(z),z,(w>>31)^1u);
}

uint32_t dc_sigmoid(uint32_t w)
{
    uint32_t z=w&~DC_SIGN;
    return result(phase(z),z,3u-(w>>31));
}

uint32_t dc_tanh(uint32_t w)
{
    uint32_t z=(w&~DC_SIGN)+0x800000u;
    uint32_t y=result(phase(z),z,4u);
    return y?y|(w&DC_SIGN):0;
}

uint32_t dc_phase(uint32_t z)
{
    return phase(z).p;
}

/* Producer for all five bits. Its work is not credited as free in dc_exp,
   dc_sigmoid, dc_tanh: those use the same algorithm but one projection only. */
uint32_t dc_packet(uint32_t z)
{
    Phase p=phase(z);
    if (p.p==DC_NO) return DC_NO;
    uint32_t a=p.p;
    for (uint32_t f=0;f<5u;++f) {
        uint32_t p0=initial(p.p,z,p.t,f);
        uint32_t v=select_side(p,p.t,f,p0);
        if (v==DC_NO) return DC_NO;
        a|=v<<f;
    }
    return a;
}

/* Decode only well-formed packets from the included producer. */
uint32_t dc_decode(uint32_t z,uint32_t p,uint32_t f)
{
    if (z-DC_LO>=DC_SPAN || f>=5u || (p>>29)==7u) return 0;
    uint32_t t=z<DC_CUT, a=initial(p,z,t,f), b=(p>>f)&1u;
    return increasing(t,f)?a+b:a-b;
}
