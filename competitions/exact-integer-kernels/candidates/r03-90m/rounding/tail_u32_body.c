/* All products and accumulators in this implementation are 32 bits.
   Arithmetic right shifts are required, as in the public parent implementation. */
static int32_t rounding_mul15(int32_t a,int32_t t)
{
    int32_t low=(int32_t)((uint32_t)a&32767u)*t;
    return (a>>15)*t+(low>>15);
}
static void rounding_tail_state32(uint32_t w,uint32_t *mantissa,uint32_t *fraction,uint32_t *exponent)
{
    const struct rounding_row *r=rounding_rows+((w-0x3e000000u)>>16);
    int32_t t=(int32_t)(w&65535u)-32768;
    int32_t v=r->c3+((r->c4*t)>>15);
    v=r->c2+rounding_mul15(v,t);
    v=(int32_t)(r->fractions>>16)+rounding_mul15(v,t);
    v=rounding_mul15(v,t);
    int32_t low=(int32_t)((uint32_t)r->c1_hi&32767u)*t;
    int32_t q=(r->c1_hi>>15)*t+(low>>15);
    int32_t remainder=(int32_t)(((uint32_t)low&32767u)<<1);
    int32_t tail=(int32_t)(r->fractions&65535u)+remainder+v;
    *mantissa=(uint32_t)((int32_t)(r->base&0xffffffu)+q+(tail>>16));
    *fraction=(uint32_t)tail&65535u;
    *exponent=r->base>>24;
}
static uint32_t rounding_apply_exception32(uint32_t w,uint32_t kind,uint32_t output)
{
    uint32_t key=w-0x3e000000u,lo=0u,hi=3421u;
    while (lo<hi) {
        uint32_t mid=lo+((hi-lo)>>1);
        if ((rounding_exceptions[mid]&0x03ffffffu)<key) lo=mid+1u;
        else hi=mid;
    }
    if (lo<3421u && (rounding_exceptions[lo]&0x03ffffffu)==key) {
        uint32_t code=(rounding_exceptions[lo]>>(26u+2u*kind))&3u;
        output+=(uint32_t)(code==1u);
        output-=(uint32_t)(code==2u);
    }
    return output;
}
static uint32_t rounding_tail_u32(uint32_t w,uint32_t kind)
{
    uint32_t m,f,e,result,ambiguous;
    rounding_tail_state32(w,&m,&f,&e);
    if (kind==0u) {
        uint32_t remainder=f,halfway=32768u;
        if (m<0x800000u) {
            m=(m<<1)|(f>>15);remainder=f&32767u;halfway=16384u;--e;
        } else if (m>=0x1000000u) {
            remainder=((m&1u)<<16)|f;m>>=1;halfway=65536u;++e;
        }
        uint32_t distance=remainder>=halfway?remainder-halfway:halfway-remainder;
        ambiguous=distance<=25u;
        m+=(remainder>halfway || (remainder==halfway && (m&1u)));
        result=(e<<23)+(m-0x800000u);
    } else if (kind==1u) {
        uint32_t shift=126u-e;
        uint32_t integer=m>>shift;
        uint32_t remainder=m&((1u<<shift)-1u);
        uint32_t halfway=1u<<(shift-1u);
        ambiguous=(remainder==halfway && f<=25u) ||
                  (remainder+1u==halfway && f>=65511u);
        integer+=(remainder>halfway || (remainder==halfway && (f || (integer&1u))));
        result=0x3f800000u-integer;
    } else {
        uint32_t r=134u-e;
        uint32_t quotient,remainder;
        if (r<16u) {
            quotient=(m<<(16u-r))|(f>>r);
            remainder=f&((1u<<r)-1u);
        } else {
            uint32_t shift=r-16u;
            quotient=m>>shift;
            remainder=((m&((1u<<shift)-1u))<<16)|f;
        }
        uint32_t floor_y=0x80000000u-quotient-(uint32_t)(remainder!=0u);
        uint32_t b=31u-(uint32_t)__builtin_clz(floor_y);
        uint32_t shift=b-23u;
        uint32_t mantissa=floor_y>>shift;
        uint32_t rem_y=floor_y&((1u<<shift)-1u);
        uint32_t half_y=1u<<(shift-1u);
        ambiguous=(rem_y==half_y && remainder==0u) ||
                  (rem_y+1u==half_y && remainder!=0u && remainder<=25u) ||
                  (rem_y==half_y && remainder!=0u && ((1u<<r)-remainder)<=25u);
        mantissa+=(rem_y>half_y || (rem_y==half_y && (remainder || (mantissa&1u))));
        result=((b+96u)<<23)+(mantissa-0x800000u);
    }
    if (ambiguous) result=rounding_apply_exception32(w,kind,result);
    return result;
}
