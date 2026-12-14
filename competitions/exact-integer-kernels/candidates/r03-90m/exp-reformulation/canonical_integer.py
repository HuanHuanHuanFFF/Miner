"""Emit Q32 degree-7 Horner arithmetic while retaining oracle range reduction."""
import hashlib,json,sys
from pathlib import Path
import mpmath as mp

mp.mp.dps=100
coeff=mp.chebyfit(lambda t:mp.power(2,t),[0,1],8)
coeff[-1]-=1
fixed=[int(mp.floor(c*2**32+mp.mpf('.5'))) for c in coeff]
assert all(0<=c<2**32 for c in fixed)
source=Path(sys.argv[1]).read_text()
begin=source.index('  double f=')
end=source.index('  buffer[used++]',begin)
new='''  if(t<0)t=0;if(t>=1)t=0x1.fffffffffffffp-1;
  uint64_t q=(uint64_t)(t*4294967296.0+0.5);
  if(q>0xffffffffu)q=0xffffffffu;
  uint64_t acc=icoeff[0];
  for(unsigned k=1;k<8;++k)acc=((acc*q+0x80000000u)>>32)+icoeff[k];
  int32_t pred=(int32_t)((acc+256u)>>9);
'''
source=source[:begin]+new+source[end:]
source=source.replace('int main(', 'static const uint32_t icoeff[8]={'+','.join(str(c)+'u' for c in fixed)+'};\nint main(')
Path(sys.argv[2]).write_text(source)
result={'coefficients_q32':fixed,'source_sha256':hashlib.sha256(Path(sys.argv[2]).read_bytes()).hexdigest(),
        'logical_lf_sha256':hashlib.sha256(source.encode()).hexdigest(),
        'products_per_horner':7,'product_format':'unsigned Q32 by Q32 to Q32, round to nearest',
        'limits':['Input reduction still uses the oracle output binade and binary64; this is a representation probe.',
                  'Whole native program is diagnostic; not an accepted integer-only candidate.']}
Path(__file__).with_name('canonical-q32-generation.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
