"""Emit a value-dependent correction-table discriminator.

Key = high bits of reduced argument + low fractional phase of polynomial.
Each entry stores -1,0,+1 when all input words agree, otherwise fallback.
Output binade and input reduction are still oracle/binary64 privileges.
"""
import hashlib,json,sys
from pathlib import Path
import mpmath as mp

mp.mp.dps=100
coeff=mp.chebyfit(lambda t:mp.power(2,t),[0,1],6)
coeff[-1]-=1
fixed=[int(mp.floor(c*2**32+mp.mpf('.5'))) for c in coeff]
assert all(0<=c<2**32 for c in fixed[:-1]) and -1024<fixed[-1]<1024
code=r'''#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <inttypes.h>
#include <time.h>
uint32_t baseline_exp(uint32_t);
static const int64_t coeff[6]={COEFFICIENTS};
struct table {unsigned h,p,n;uint32_t *count;uint8_t *mask;};
int main(int argc,char **argv) {
 if(argc!=2)return 2;
 struct table tab[9];unsigned ti=0;
 for(unsigned h=8;h<=12;h+=2)for(unsigned p=4;p<=8;p+=2){
  struct table *a=&tab[ti++];a->h=h;a->p=p;a->n=1u<<(h+p);
  a->count=(uint32_t *)calloc(a->n,4);a->mask=(uint8_t *)calloc(a->n,1);
  if(!a->count||!a->mask)return 3;
 }
 clock_t begin=clock();uint32_t N=0x01000000u,outside=0;
 for(uint32_t i=0;i<N;++i){
  uint32_t w=0xbf800000u+i,y=baseline_exp(w);float x;memcpy(&x,&w,4);
  int e=(int)(y>>23)-127;
  double t=(double)x*0x1.71547652b82fep+0-(double)e;
  if(t<0)t=0;if(t>=1)t=0x1.fffffffffffffp-1;
  uint64_t q=(uint64_t)(t*4294967296.0+0.5);if(q>0xffffffffu)q=0xffffffffu;
  int64_t acc=coeff[0];
  for(unsigned j=1;j<6;++j)acc=(int64_t)(((uint64_t)acc*q+0x80000000u)>>32)+coeff[j];
  int32_t pred=(int32_t)((acc+256)>>9);
  int32_t correction=(int32_t)(y&0x7fffff)-pred;
  unsigned bit=(correction>=-1&&correction<=1)?(1u<<(correction+1)):8u;
  outside+=bit==8u;
  uint32_t phase=(uint32_t)acc&511u;
  for(unsigned j=0;j<9;++j){
   struct table *a=&tab[j];uint32_t key=((uint32_t)q>>(32-a->h))<<a->p;
   key|=phase>>(9-a->p);++a->count[key];a->mask[key]|=(uint8_t)bit;
  }
 }
 for(unsigned j=0;j<9;++j){
  struct table *a=&tab[j];uint64_t accepted=0;uint32_t used=0,conflicts=0;
  uint8_t *packed=(uint8_t *)calloc((a->n+3)/4,1);if(!packed)return 4;
  for(unsigned k=0;k<a->n;++k){
   uint8_t mask=a->mask[k],code=mask==1?1:mask==2?2:mask==4?3:0;
   if(mask)++used;if(mask&&!code)++conflicts;if(code)accepted+=a->count[k];
   packed[k>>2]|=(uint8_t)(code<<(2*(k&3)));
  }
  char path[4096];snprintf(path,sizeof(path),"%s/value-table-h%u-p%u.bin",argv[1],a->h,a->p);
  FILE *f=fopen(path,"wb");if(!f||fwrite(packed,1,(a->n+3)/4,f)!=(a->n+3)/4)return 5;fclose(f);
  printf("h=%u phase=%u bytes=%u used_keys=%u conflicting_keys=%u accepted=%" PRIu64 " total=%u\n",a->h,a->p,(a->n+3)/4,used,conflicts,accepted,N);
  free(packed);free(a->count);free(a->mask);
 }
 printf("outside_correction_range=%u seconds=%.6f\n",outside,(double)(clock()-begin)/CLOCKS_PER_SEC);
 return 0;
}
'''.replace('COEFFICIENTS',','.join(str(c)+'ll' for c in fixed))
Path(sys.argv[1]).write_text(code)
record={'source_sha256':hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest(),
        'logical_lf_sha256':hashlib.sha256(code.encode()).hexdigest(),'coefficients_q32':fixed,
        'polynomial_degree':5,'key':'argument high h bits and output-polynomial fractional phase p bits',
        'entry_bits':2,'values':['fallback','-1','0','+1'],
        'domain':'all 16,777,216 words in -4<x<=-1',
        'limits':['Binade and initial range reduction are oracle/binary64 privileges.',
                  'Table acceptance is a complete census for this diagnostic mapping, not a legal runtime candidate.',
                  'No official target score or fivefold claim.']}
Path(__file__).with_name('value-table-generation.json').write_text(json.dumps(record,indent=2))
print(json.dumps(record,indent=2))
