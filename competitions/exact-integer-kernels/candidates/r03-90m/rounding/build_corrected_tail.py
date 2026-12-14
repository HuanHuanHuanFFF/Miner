"""Build sparse correction fragment plus a full-domain ambiguity collector."""
import hashlib,json,pathlib
import numpy as np
R=pathlib.Path(__file__).resolve().parent
base=(R/'shared_tail_quartic.c').read_text()
exc=np.load(R/'integer-exceptions.npz')
words,masks=exc['words'],exc['masks']
assert len(words)<65536 and np.all(words[1:]>words[:-1])
packed=(words.astype(np.uint64)-0x3e000000)|(masks.astype(np.uint64)<<26)
table='\nstatic const uint32_t rounding_exceptions[%d] = {\n'%len(words)
for i in range(0,len(words),8):table+='    '+','.join('0x%08xu'%int(v) for v in packed[i:i+8])+',\n'
table+='};\n'
state='''
static uint64_t rounding_tail_numerator(uint32_t w,uint32_t kind,uint32_t *denom)
{
    const struct rounding_row *r=rounding_rows+((w-0x3e000000u)>>16);
    int32_t t=(int32_t)(w&65535u)-32768;
    int64_t v=r->c3+(((int64_t)r->c4*t)>>15);
    v=r->c2+((v*t)>>15);
    v=((int64_t)r->c1_hi*65536)+(r->fractions>>16)+((v*t)>>15);
    int64_t c0=((int64_t)(r->base&0xffffffu)*65536)+(r->fractions&65535u);
    uint64_t p=(uint64_t)(c0+((v*t)>>15));
    uint32_t d=166u-(r->base>>24);
    *denom=d;
    if (kind==1u) p=(1ull<<d)-p;
    if (kind==2u) p=(1ull<<d)-2u*p;
    return p;
}
static uint32_t rounding_tail_ambiguous(uint64_t n,uint32_t kind)
{
    uint32_t shift=40u-(uint32_t)__builtin_clzll(n);
    uint64_t remainder=n&((1ull<<shift)-1ull);
    uint64_t halfway=1ull<<(shift-1u);
    uint64_t distance=remainder>=halfway ? remainder-halfway : halfway-remainder;
    return distance<=(kind==2u ? 50u : 25u);
}
static uint32_t rounding_tail_corrected(uint32_t w,uint32_t kind)
{
    uint32_t d;
    uint64_t n=rounding_tail_numerator(w,kind,&d);
    uint32_t output=rounding_dyadic(n,d);
    if (rounding_tail_ambiguous(n,kind)) {
        uint32_t key=w-0x3e000000u;
        uint32_t lo=0u,hi=ROUNDING_EXCEPTION_COUNT;
        while (lo<hi) {
            uint32_t mid=lo+((hi-lo)>>1);
            if ((rounding_exceptions[mid]&0x03ffffffu)<key) lo=mid+1u;
            else hi=mid;
        }
        if (lo<ROUNDING_EXCEPTION_COUNT && (rounding_exceptions[lo]&0x03ffffffu)==key) {
            uint32_t code=(rounding_exceptions[lo]>>(26u+2u*kind))&3u;
            output+=(code==1u)-(code==2u);
        }
    }
    return output;
}
'''.replace('ROUNDING_EXCEPTION_COUNT',str(len(words))+'u')
source=base+table+state
(R/'shared_tail_corrected.c').write_bytes(source.encode())
wrapper='''/* Host-only discovery/confirmation driver, not a candidate. */
#include <stdint.h>
#include "shared_tail_corrected.c"
void corrected_bulk(uint32_t start,uint32_t n,uint32_t *a,uint32_t *b,uint32_t *c)
{
    for (uint32_t i=0;i<n;++i) {
        a[i]=rounding_tail_corrected(start+i,0);
        b[i]=rounding_tail_corrected(start+i,1);
        c[i]=rounding_tail_corrected(start+i,2);
    }
}
uint32_t ambiguity_bulk(uint32_t start,uint32_t n,uint32_t *out_words,uint32_t *out_outputs,uint8_t *out_kinds)
{
    uint32_t count=0;
    for (uint32_t i=0;i<n;++i) {
        for (uint32_t kind=0;kind<3;++kind) {
            uint32_t d;
            uint64_t v=rounding_tail_numerator(start+i,kind,&d);
            if (rounding_tail_ambiguous(v,kind)) {
                out_words[count]=start+i;
                out_kinds[count]=(uint8_t)kind;
                out_outputs[count]=rounding_dyadic(v,d);
                ++count;
            }
        }
    }
    return count;
}
'''
(R/'corrected_bulk.c').write_bytes(wrapper.encode())
out={'base_source_sha256':hashlib.sha256(base.encode()).hexdigest(),
     'corrected_source_sha256':hashlib.sha256(source.encode()).hexdigest(),
     'exception_count':len(words),'packed_exception_bytes':len(words)*4,
     'coefficient_table_bytes':896*24,'total_table_bytes':896*24+len(words)*4,
     'error_guard_units':25,'exception_origin':'full covered-domain parent differential; independent interval confirmation follows'}
(R/'corrected-build.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
