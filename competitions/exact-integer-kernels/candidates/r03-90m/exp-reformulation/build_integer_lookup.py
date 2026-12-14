"""Remove the oracle reduction from the canonical lookup experiment."""
import argparse,hashlib,json,struct
from fractions import Fraction
from pathlib import Path
from build import array

HERE=Path(__file__).parent

def reciprocal_constant():
    # ln(2)=2*atanh(1/3); the remaining positive geometric tail is enclosed.
    lo=sum((Fraction(2, (2*k+1)*3**(2*k+1)) for k in range(128)),Fraction(0))
    tail=Fraction(2,257*3**257)*Fraction(9,8)
    lower=Fraction(1<<39,1)/(lo+tail);upper=Fraction(1<<39,1)/lo
    def nearest(q):return (2*q.numerator+q.denominator)//(2*q.denominator)
    a,b=nearest(lower),nearest(upper)
    assert a==b
    return a

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=('prepare','probe','entry'));p.add_argument('output',type=Path)
    p.add_argument('--input',type=Path)
    p.add_argument('--parent',type=Path)
    args=p.parse_args();constant=reciprocal_constant()
    if args.mode=='prepare':
        source=args.input.read_text()
        expected='static const int64_t coeff[6]={8133612ll,38438198ll,239918321ll,1031401256ll,2977075864ll,-437ll};'
        assert expected in source, 'census polynomial differs from canonical_lookup.c'
        old='''  int e=(int)(y>>23)-127;
  double t=(double)x*0x1.71547652b82fep+0-(double)e;
  if(t<0)t=0;if(t>=1)t=0x1.fffffffffffffp-1;
  uint64_t q=(uint64_t)(t*4294967296.0+0.5);if(q>0xffffffffu)q=0xffffffffu;'''
        new=f'''  uint32_t e=i>>23,m=(w&0x7fffffu)|0x800000u;
  uint32_t shift=30u-e;
  uint64_t magnitude=((uint64_t)m*{constant}ull+((uint64_t)1u<<(shift-1u)))>>shift;
  uint32_t q=0u-(uint32_t)magnitude;
  uint32_t bias=127u-(uint32_t)(magnitude>>32)-(q!=0);'''
        assert source.count(old)==1
        source=source.replace(old,new)
        source=source.replace('(int32_t)(y&0x7fffff)-pred','(int32_t)(y-(bias<<23)) - pred')
        source=source.replace('value-table-h','integer-value-table-h')
        source=source.replace('float x;memcpy(&x,&w,4);','')
    else:
        raw=args.input.read_bytes();assert len(raw)==16384
        words=struct.unpack('<4096I',raw)
        source=f'#define EIK_R03_INV_LN2_Q39 {constant}ull\n'
        source+=array('uint32_t','eik_r03_canonical_table',words)
        source+=Path(__file__).with_name('canonical_lookup.c').read_text()
        if args.mode=='entry':
            parent=args.parent.read_bytes()
            assert hashlib.sha256(parent).hexdigest()=='88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3'
            entry='uint32_t eik_exp(uint32_t w)\n{\n'
            text=parent.decode();assert text.count(entry)==1
            source=text.replace(entry,source+'\n'+entry+'    uint32_t answer=eik_r03_canonical_lookup(w);\n    if(answer) return answer;\n')
        else:
            source+='\nuint32_t probe_exp(uint32_t w) { return eik_r03_canonical_lookup(w); }\n'
    args.output.write_text(source)
    raw=args.output.read_bytes()
    info={'mode':args.mode,'source_sha256':hashlib.sha256(raw).hexdigest(),
          'logical_lf_sha256':hashlib.sha256(source.encode()).hexdigest(),
          'source_bytes':len(raw),'inverse_ln2_q39':constant,
          'constant_certification':'exact rational atanh series with outward tail; both bounds round identically',
          'oracle_reduction':False}
    (HERE/f'integer-lookup-{args.mode}.json').write_text(json.dumps(info,indent=2))
    print(json.dumps(info,indent=2))

if __name__=='__main__':main()
