"""Oracle-binade nonlinear transform / exact correction storage probe.

The normalized binade is deliberately obtained from the exact parent output.
The polynomial uses binary64 in this diagnostic. Neither privilege is legal
candidate implementation. This is an optimistic representation discriminator.
"""
import argparse, hashlib, json, math, subprocess, zlib
from collections import Counter
from pathlib import Path
import mpmath as mp
import numpy as np

HERE=Path(__file__).parent

def generate(path):
    mp.mp.dps=100
    rows=[]
    errors=[]
    for degree in range(2,8):
        poly,err=mp.chebyfit(lambda t:mp.power(2,t),[0,1],degree+1,error=True)
        rows.append('{'+','.join(float(c).hex() for c in poly)+','+','.join('0' for _ in range(7-degree))+'}')
        errors.append({'degree':degree,'sampled_chebyfit_error_ulp':float(err*2**23),
                       'coefficients_binary64_hex':[float(c).hex() for c in poly]})
    code='''#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <io.h>
#include <fcntl.h>
uint32_t baseline_exp(uint32_t);
static const double coeff[6][8]={ROWS};
int main(int argc,char **argv) {
 if(argc!=4)return 2;
 unsigned degree=(unsigned)strtoul(argv[1],0,0);
 uint32_t start=(uint32_t)strtoul(argv[2],0,0),count=(uint32_t)strtoul(argv[3],0,0);
 if(degree<2||degree>7)return 3;
 _setmode(_fileno(stdout),_O_BINARY);
 int32_t buffer[16384];unsigned used=0;
 for(uint32_t i=0;i<count;++i) {
  uint32_t w=start+i,y=baseline_exp(w);float x;memcpy(&x,&w,4);
  int e=(int)(y>>23)-127;
  double t=(double)x*0x1.71547652b82fep+0-(double)e;
  double f=coeff[degree-2][0];
  for(unsigned k=1;k<=degree;++k)f=f*t+coeff[degree-2][k];
  double scaled=(f-1.0)*8388608.0;
  int32_t pred=(int32_t)(scaled>=0?scaled+0.5:scaled-0.5);
  buffer[used++]=(int32_t)(y&0x7fffff)-pred;
  if(used==16384) { if(fwrite(buffer,4,used,stdout)!=used)return 4;used=0; }
 }
 if(used&&fwrite(buffer,4,used,stdout)!=used)return 4;
 return 0;
}
'''.replace('ROWS',','.join(rows))
    path.write_text(code)
    (HERE/'canonical-polynomials.json').write_text(json.dumps(errors,indent=2))

def analyze(exe,outdir,count,degrees=range(2,8),tag=''):
    results=[]
    for degree in degrees:
        proc=subprocess.Popen([str(exe),str(degree),'0xbf800000',str(count)],stdout=subprocess.PIPE)
        z=zlib.compressobj(9);zd=zlib.compressobj(9)
        hist=Counter();rawsha=hashlib.sha256();n=0;previous=0
        out=outdir/f'canonical-{tag}degree{degree}.zlib'
        deltaout=outdir/f'canonical-{tag}degree{degree}-delta.zlib'
        with out.open('wb') as f,deltaout.open('wb') as fd:
            while block:=proc.stdout.read(1<<20):
                assert len(block)%4==0
                rawsha.update(block);f.write(z.compress(block))
                a=np.frombuffer(block,dtype='<i4')
                vals,counts=np.unique(a,return_counts=True)
                hist.update({int(v):int(c) for v,c in zip(vals,counts)})
                delta=np.diff(a,prepend=previous).astype('<i4')
                previous=int(a[-1]);fd.write(zd.compress(delta.tobytes()))
                n+=len(a)
            f.write(z.flush());fd.write(zd.flush())
        assert proc.wait()==0 and n==count
        entropy=-sum((v/n)*math.log2(v/n) for v in hist.values())
        item={'degree':degree,'count':n,'nonzero':n-hist[0],'distinct_corrections':len(hist),
              'minimum_correction':min(hist),'maximum_correction':max(hist),
              'zero_order_entropy_bits_per_word':entropy,'zlib_bytes':out.stat().st_size,
              'delta_zlib_bytes':deltaout.stat().st_size,'raw_sha256':rawsha.hexdigest(),
              'zlib_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),
              'delta_zlib_sha256':hashlib.sha256(deltaout.read_bytes()).hexdigest()}
        results.append(item);print(json.dumps(item),flush=True)
        (outdir/f'canonical-{tag}degree{degree}-histogram.json').write_text(json.dumps(dict(sorted(hist.items())),separators=(',',':')))
    report={'start_word':'0xbf800000','count':count,'interval':'[-4,-1] with -4 excluded',
            'function':'exp','results':results,'limits':[
              'Oracle output binade is supplied; its runtime computation cost is omitted.',
              'Binary64 polynomial and range reduction are diagnostic privileges, not allowed candidate code.',
              'Chebyshev sampled errors and correction coding sizes are empirical, not universal lower bounds.',
              'Horner evaluation requires degree multiplications in addition to range reduction.',
              'Compressed streams do not provide constant-time random access.']}
    if tag:
        report['variant_tag']=tag
        report['limits'].append('For tagged integer variants, inspect their generator for the arithmetic that replaces the binary64 polynomial.')
    (outdir/f'canonical-{tag}correction-results.json').write_text(json.dumps(report,indent=2))

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--generate',type=Path);p.add_argument('--exe',type=Path)
    p.add_argument('--output',type=Path,default=HERE);p.add_argument('--count',type=int,default=16777216)
    p.add_argument('--degrees',default='2,3,4,5,6,7');p.add_argument('--tag',default='')
    args=p.parse_args()
    if args.generate:generate(args.generate)
    if args.exe:analyze(args.exe,args.output,args.count,[int(x) for x in args.degrees.split(',')],args.tag)

if __name__=='__main__':main()
