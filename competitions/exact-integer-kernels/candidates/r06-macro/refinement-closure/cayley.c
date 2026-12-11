/* Table-free all-range diagnostic for sigmoid/tanh. eik.h is force-included.
 * Every operation is integer. DEFERS only when the bounded interval is not
 * entirely in a single RNE cell; the official exact-c adapter is external
 * to this experiment. No prior champion algorithms or tables.
 */
#define RC_DIGITS 13
#define RC_DEFERS 0x7f800000u
typedef struct { uint32_t v[RC_DIGITS]; } rc_big;

static rc_big rc_one(uint32_t p)
{
    rc_big q = {{0}};
    q.v[p] = 1;
    return q;
}

static uint32_t rc_nonzero(const rc_big *a, uint32_t p)
{
    uint32_t r=0;
    for (uint32_t i=0;i<=p;++i) r |= a->v[i];
    return r != 0u;
}

static uint32_t rc_order(const rc_big *a, const rc_big *b, uint32_t p)
{
    /* 0 below, 1 equal, 2 above. */
    for (uint32_t i=p+1u;i!=0u;--i) {
        uint32_t x=a->v[i-1u], y=b->v[i-1u];
        if (x!=y) return 2u*(x>y);
    }
    return 1;
}

static void rc_inc(rc_big *a, uint32_t p)
{
    uint32_t carry=1;
    for (uint32_t i=0;i<=p && carry;++i) {
        uint32_t z=a->v[i]+carry;
        a->v[i]=z&65535u;
        carry=z>>16;
    }
}

static void rc_add(rc_big *a, const rc_big *b, uint32_t p)
{
    uint32_t carry=0;
    for (uint32_t i=0;i<=p;++i) {
        uint32_t z=a->v[i]+b->v[i]+carry;
        a->v[i]=z&65535u;
        carry=z>>16;
    }
}

static void rc_sub(rc_big *a, const rc_big *b, uint32_t p)
{
    uint32_t borrow=0;
    for (uint32_t i=0;i<=p;++i) {
        uint32_t z=a->v[i]-b->v[i]-borrow;
        a->v[i]=z&65535u;
        borrow=z>>31;
    }
}

static void rc_double(rc_big *a, uint32_t p)
{
    uint32_t carry=0;
    for (uint32_t i=0;i<=p;++i) {
        uint32_t z=(a->v[i]<<1)|carry;
        a->v[i]=z&65535u;
        carry=z>>16;
    }
}

static rc_big rc_mul(const rc_big *a, const rc_big *b, uint32_t p,
                     uint32_t upper)
{
    uint32_t z[2u*RC_DIGITS] = {0};
    for (uint32_t i=0;i<=p;++i) {
        uint32_t carry=0;
        for (uint32_t j=0;j<=p;++j) {
            uint32_t t=a->v[i]*b->v[j]+z[i+j]+carry;
            z[i+j]=t&65535u;
            carry=t>>16;
        }
        z[i+p+1u]=carry;
    }
    rc_big r = {{0}};
    uint32_t sticky=0;
    for (uint32_t i=0;i<p;++i) sticky |= z[i];
    for (uint32_t i=0;i<=p;++i) r.v[i]=z[i+p];
    if (upper && sticky) rc_inc(&r,p);
    return r;
}

static void rc_divsmall(rc_big *a, uint32_t div, uint32_t p, uint32_t upper)
{
    uint32_t r=0;
    for (uint32_t j=p+1u;j!=0u;--j) {
        uint32_t k=j-1u;
        uint32_t v=(r<<16)|a->v[k];
        uint32_t d=v/div;
        a->v[k]=d;
        r=v-d*div;
    }
    if (upper && r) rc_inc(a,p);
}

static rc_big rc_fraction(rc_big rem, const rc_big *den, uint32_t p,
                           uint32_t upper)
{
    /* Given 0<=rem<den, restoring division gives Qp quotient and sticky. */
    rc_big q = {{0}};
    for (uint32_t j=16u*p;j!=0u;--j) {
        rc_double(&rem,p);
        if (rc_order(&rem,den,p)) {
            rc_sub(&rem,den,p);
            q.v[(j-1u)>>4] |= 1u<<((j-1u)&15u);
        }
    }
    if (upper && rc_nonzero(&rem,p)) rc_inc(&q,p);
    return q;
}

static uint32_t rc_initial_round(rc_big r, const rc_big *den, uint32_t p)
{
    if (!rc_nonzero(&r,p)) return 0;
    uint32_t e=127;
    for (; e>1u && !rc_order(&r,den,p); --e) rc_double(&r,p);
    uint32_t q=rc_order(&r,den,p)!=0u;
    if (q) rc_sub(&r,den,p);
    for (uint32_t i=0;i<23u;++i) {
        rc_double(&r,p);
        q<<=1;
        if (rc_order(&r,den,p)) {
            rc_sub(&r,den,p);
            q|=1u;
        }
    }
    rc_double(&r,p);
    uint32_t h=rc_order(&r,den,p);
    q += h==2u || (h==1u && (q&1u));
    return ((e-1u)<<23)+q;
}

static uint32_t rc_upper_in_same_cell(const rc_big *n, const rc_big *den,
                                     uint32_t y, uint32_t p)
{
    if (y==0x3f800000u) return 1u; /* all analytic outputs <=1 */
    uint32_t e=y>>23;
    uint32_t m=((y&0x007fffffu)+(e?0x00800000u:0u))*2u+1u;
    uint32_t s=151u-(e?e:1u);
    uint32_t hi[RC_DIGITS+2] = {0};
    uint64_t carry=0;
    for (uint32_t i=0;i<=p;++i) {
        uint64_t v=(uint64_t)den->v[i]*(uint64_t)m+carry;
        hi[i]=(uint32_t)v&65535u;
        carry=v>>16;
    }
    hi[p+1u]=(uint32_t)carry&65535u;
    hi[p+2u]=(uint32_t)carry>>16;
    uint32_t whole=s>>4, bits=s&15u;
    for (uint32_t a=p+whole+2u;a!=0u;--a) {
        uint32_t j=a-1u, u=0;
        if (j>=whole) {
            uint32_t k=j-whole;
            if (k<=p) u=(n->v[k]<<bits)&65535u;
            if (bits && k && k<=p+1u) u|=n->v[k-1u]>>(16u-bits);
        }
        uint32_t v=j<=p+2u?hi[j]:0u;
        if (u!=v) return u<v;
    }
    return !(y&1u); /* exact midpoint: low word even */
}

static uint32_t rc_cayley_core(uint32_t w, uint32_t kind, uint32_t p)
{
    uint32_t mag=w&0x7fffffffu;
    uint32_t mant=0x00800000u|(mag&0x007fffffu);
    /* kind=0: sigmoid; kind=1: tanh. y=2*|x| for tanh. */
    uint32_t ey=(mag>>23)+kind;
    uint32_t n=ey>123u?ey-123u:0u;
    uint32_t shift=(16u*p+ey)-(151u+n); /* put z=(y/2^n)/2 in Qp */
    rc_big z={ {0} };
    for (uint32_t j=0;j<24u;++j) {
        uint32_t k=shift+j;
        z.v[k>>4]|=((mant>>j)&1u)<<(k&15u);
    }
    rc_big one=rc_one(p), clo=one, chi=one, slo={{0}}, shi={{0}}, l=one, h=one;
    uint32_t d=p==4u?10u:26u;
    for (uint32_t i=1;i<=d;++i) {
        l=rc_mul(&l,&z,p,0); h=rc_mul(&h,&z,p,1);
        rc_divsmall(&l,i,p,0); rc_divsmall(&h,i,p,1);
        if (i&1u) { rc_add(&slo,&l,p); rc_add(&shi,&h,p); }
        else      { rc_add(&clo,&l,p); rc_add(&chi,&h,p); }
    }
    rc_inc(&chi,p); rc_inc(&shi,p);
    rc_big ld=clo, hd=chi;
    rc_add(&ld,&shi,p); rc_add(&hd,&slo,p);
    rc_sub(&clo,&shi,p); rc_sub(&chi,&slo,p);
    l=rc_fraction(clo,&ld,p,0); h=rc_fraction(chi,&hd,p,1);
    for (uint32_t j=0;j<n;++j) { l=rc_mul(&l,&l,p,0); h=rc_mul(&h,&h,p,1); }
    rc_big fl=one, fh=one;
    if (kind || !(w>>31)) {
        ld=h; hd=l;
        if (kind) { rc_sub(&fl,&h,p); rc_sub(&fh,&l,p); }
    } else {
        ld=l; hd=h; fl=l; fh=h;
    }
    rc_add(&ld,&one,p); rc_add(&hd,&one,p);
    uint32_t y=rc_initial_round(fl,&ld,p);
    if (!rc_upper_in_same_cell(&fh,&hd,y,p)) return RC_DEFERS;
    return y|(kind?(w&0x80000000u):0u);
}

static uint32_t rc_cayley(uint32_t w, uint32_t kind)
{
    uint32_t mag=w&0x7fffffffu;
    if (mag>0x7f800000u) return w|0x00400000u;
    if (mag>=0x43000000u) {
        if (kind) return (w&0x80000000u)|0x3f800000u;
        return (w>>31)?0u:0x3f800000u;
    }
    if (mag<0x30800000u) return kind?w:0x3f000000u; /* below 2^-30 */
    if (mag<0x41800000u) {
        uint32_t r=rc_cayley_core(w,kind,4);
        if (r!=RC_DEFERS) return r;
    }
    return rc_cayley_core(w,kind,12);
}

uint32_t rc_sigmoid(uint32_t w) { return rc_cayley(w,0); }
uint32_t rc_tanh(uint32_t w) { return rc_cayley(w,1); }
