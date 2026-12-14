"""Generate a quartic logistic-tail fragment using outward integer intervals.

All generator arithmetic below is integer/rational. exp is bounded by an
80-term positive Taylor series on [0,1], followed by four squarings. This
certifies coefficient quantization, not the correctness of the C compiler.
"""
import hashlib,json,math,pathlib
from fractions import Fraction
R=pathlib.Path(__file__).resolve().parent
BITS=224
S=1<<BITS
class I:
    __slots__=('lo','hi')
    def __init__(self,lo,hi=None):self.lo,self.hi=lo,lo if hi is None else hi
    @staticmethod
    def rational(n,d=1):return I(n*S//d,-((-n*S)//d))
    def __add__(self,b):return I(self.lo+b.lo,self.hi+b.hi)
    def __neg__(self):return I(-self.hi,-self.lo)
    def __sub__(self,b):return self+-b
    def __mul__(self,b):
        products=[self.lo*b.lo,self.lo*b.hi,self.hi*b.lo,self.hi*b.hi]
        return I(min(products)//S,-((-max(products))//S))
    def __truediv__(self,b):
        if b.hi<0:return (-self)/(-b)
        assert b.lo>0
        pairs=[(self.lo*S,b.lo),(self.lo*S,b.hi),(self.hi*S,b.lo),(self.hi*S,b.hi)]
        return I(min(n//d for n,d in pairs),max(-((-n)//d) for n,d in pairs))
    def scale(self,k):return I(self.lo*k,self.hi*k) if k>=0 else I(self.hi*k,self.lo*k)
    def sqrt(self):
        assert self.lo>=0
        a=math.isqrt(self.lo*S);b=math.isqrt(self.hi*S)
        return I(a,b+(b*b<self.hi*S))
    def exp_positive(self):
        assert 0<=self.lo<=self.hi<=16*S
        z=self/I.rational(16)
        total=term=I.rational(1)
        for k in range(1,81):
            term=(term*z)/I.rational(k)
            total=total+term
        # For 0<=z<=1: sum_{k=81}^infty z^k/k! <= (1/81!)*(82/81).
        tail_num,tail_den=82,81*math.factorial(81)
        tail_hi=-((-tail_num*S)//tail_den)
        total=I(total.lo,total.hi+tail_hi)
        for _ in range(4):total=total*total
        return total
    def nearest(self):
        lo=(self.lo+S//2)//S;hi=(self.hi+S//2)//S
        assert lo==hi,(lo,hi)
        return lo

ONE=I.rational(1)
sqrt5=I.rational(5).sqrt()
n1=(I.rational(10)+sqrt5.scale(2)).sqrt()/I.rational(4)
n2=(I.rational(10)-sqrt5.scale(2)).sqrt()/I.rational(4)
nodes=[-n1,-n2,I.rational(0),n2,n1]

def basis(i):
    poly=[ONE];denom=ONE
    for j in range(5):
        if i==j:continue
        nxt=[I.rational(0) for _ in range(len(poly)+1)]
        for k,a in enumerate(poly):nxt[k]=nxt[k]-a*nodes[j];nxt[k+1]=nxt[k+1]+a
        poly=nxt;denom=denom*(nodes[i]-nodes[j])
    return [v/denom for v in poly]
BASES=[basis(i) for i in range(5)]

def exact_word(w):
    exponent=((w>>23)&255)-127
    mantissa=(w&0x7fffff)|0x800000
    return I.rational(mantissa,1<<(23-exponent))

def coefficients(w):
    a,b=exact_word(w),exact_word(w+65536)
    center=(a+b)/I.rational(2);half=(b-a)/I.rational(2)
    vals=[ONE/(ONE+(center+half*n).exp_positive()) for n in nodes]
    pc=ONE/(ONE+center.exp_positive())
    exponent=pc.lo.bit_length()-1-BITS
    assert (1<<(BITS+exponent))<=pc.lo and pc.hi<(1<<(BITS+exponent+1))
    coeff=[I.rational(0) for _ in range(5)]
    for val,bs in zip(vals,BASES):
        for j in range(5):coeff[j]=coeff[j]+val*bs[j]
    scale=1<<(39-exponent)
    quant=[v.scale(scale).nearest() for v in coeff]
    # Bounds are exact 224-bit fixed-point intervals before coefficient rounding.
    proof={'word':hex(w),'exponent':exponent,'quantized_coefficients':quant,
           'coefficient_bounds':[[str(v.lo*scale),str(v.hi*scale)] for v in coeff]}
    return exponent,quant,proof

def main():
    rows=[];cert=[]
    for w in range(0x3e000000,0x41800000,65536):
        e,c,proof=coefficients(w);cert.append(proof)
        assert 0<=c[0]>>16<1<<24
        packed0=((e+127)<<24)|(c[0]>>16)
        packed1=((c[1]&65535)<<16)|(c[0]&65535)
        rows.append((packed0,packed1,c[1]>>16,c[2],c[3],c[4]))
    header='''/* Research fragment: certified coefficients, covered z in [1/8,16).
   No full-domain candidate or official validation is claimed. */
struct rounding_row { uint32_t base, fractions; int32_t c1_hi,c2,c3,c4; };
static const struct rounding_row rounding_rows[896] = {\n'''
    body=''.join('    {0x%08xu,0x%08xu,%d,%d,%d,%d},\n'%r for r in rows)
    suffix='''};
static uint32_t rounding_dyadic(uint64_t n, uint32_t denominator_exponent)
{
    uint32_t k=63u-(uint32_t)__builtin_clzll(n);
    uint32_t shift=k-23u;
    uint32_t mantissa=(uint32_t)(n>>shift);
    uint64_t remainder=n&((1ull<<shift)-1ull);
    uint64_t halfway=1ull<<(shift-1u);
    mantissa+=(remainder>halfway || (remainder==halfway && (mantissa&1u)));
    return ((k+127u-denominator_exponent)<<23)+(mantissa-0x800000u);
}
/* kind: 0=p(z), 1=1-p(z), 2=tanh(z/2)=1-2p(z). */
static uint32_t rounding_tail_approx(uint32_t w,uint32_t kind)
{
    const struct rounding_row *r=rounding_rows+((w-0x3e000000u)>>16);
    int32_t t=(int32_t)(w&65535u)-32768;
    int64_t v=r->c3+(((int64_t)r->c4*t)>>15);
    v=r->c2+((v*t)>>15);
    v=((int64_t)r->c1_hi*65536)+(r->fractions>>16)+((v*t)>>15);
    int64_t c0=((int64_t)(r->base&0xffffffu)*65536)+(r->fractions&65535u);
    uint64_t p=(uint64_t)(c0+((v*t)>>15));
    uint32_t d=166u-(r->base>>24);
    if (kind==1u) p=(1ull<<d)-p;
    if (kind==2u) p=(1ull<<d)-2u*p;
    return rounding_dyadic(p,d);
}
'''
    source=header+body+suffix
    (R/'shared_tail_quartic.c').write_bytes(source.encode())
    proof={'generator_sha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
           'source_sha256':hashlib.sha256(source.encode()).hexdigest(),'interval_fractional_bits':BITS,
           'exp_taylor_degree':80,'rows':896,'coefficients_certified_nearest':True,'cells':cert}
    (R/'coefficient-certificate.json').write_text(json.dumps(proof,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in proof.items() if k!='cells'}))
if __name__=='__main__':main()
