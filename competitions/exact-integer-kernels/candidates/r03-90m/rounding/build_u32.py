import hashlib,json,pathlib,re
R=pathlib.Path(__file__).resolve().parent
s=(R/'shared_tail_corrected.c').read_text()
rows=s[:s.index('static uint32_t rounding_dyadic')]
first=s.index('static const uint32_t rounding_exceptions')
last=s.index('};',first)+2
source=rows+s[first:last]+'\n'+(R/'tail_u32_body.c').read_text()
assert 'int64_t' not in source and not re.search(r'\b[0-9][0-9A-Fa-fx]*[uU][lL]{2}\b',source)
(R/'shared_tail_u32.c').write_bytes(source.encode())
wrapper='''#include <stdint.h>
#include "shared_tail_u32.c"
void u32_bulk(uint32_t start,uint32_t n,uint32_t *a,uint32_t *b,uint32_t *c)
{
    for (uint32_t i=0;i<n;++i) {
        a[i]=rounding_tail_u32(start+i,0u);
        b[i]=rounding_tail_u32(start+i,1u);
        c[i]=rounding_tail_u32(start+i,2u);
    }
}
'''
(R/'u32_bulk.c').write_bytes(wrapper.encode())
print(json.dumps({'source_sha256':hashlib.sha256(source.encode()).hexdigest(),'source_bytes':len(source),'status':'unverified arithmetic-equivalent research fragment'}))
