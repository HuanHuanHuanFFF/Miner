"""Test integer operands for surviving A=+/-2^-q quadratic cells.

The probe realizes floor((u*(B+s*u)+C+2^(q-1))/2^q)+base.
It records operand and product widths; it is not a complete candidate.
"""
import csv
import hashlib
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
RT=ROOT.parents[4]/'.runtime/eik-r03-inverse'
data=np.memmap(RT/'sigmoid-core.bin',dtype='<u4',mode='r')
results=[];n=1<<14;t=np.arange(n,dtype=np.int64)
for row in csv.DictReader((RT/'sigmoid-dyadic-summary.csv').open()):
    if row['verdict']!='FEASIBLE_CLOSED_STRIPS':continue
    start=int(row['word'],16);ys=data[start-0x3f000000:start-0x3f000000+n].astype(np.int64)
    sign,q=int(row['sign']),int(row['q']);scale=1<<q
    if q==0:
        results.append({'word':row['word'],'status':'AFFINE_DEGENERATE','sign':sign,'q':q});continue
    num,den=int(row['feasible_slope_num']),int(row['feasible_slope_den']);first=-((-num)//den)
    found=None
    for b in range(first,first+16):
        residue=(ys-int(ys[0]))*scale-sign*t*t-b*t
        lower=int(residue.max())-scale//2;upper=int(residue.min())+scale//2-1
        if lower>upper:continue
        c=(lower+upper)//2
        product=t*(b+sign*t)
        actual=int(ys[0])+((product+c+scale//2)>>q)
        assert np.array_equal(actual,ys)
        found={'word':row['word'],'status':'INTEGER_FACTOR_ALL_WORDS','sign':sign,'q':q,
               'base_word':int(ys[0]),'B':b,'C':c,'C_interval':[lower,upper],
               'operand_min':int((b+sign*t).min()),'operand_max':int((b+sign*t).max()),
               'max_product':int(np.abs(product).max()),
               'product_magnitude_bits':int(np.abs(product).max()).bit_length(),
               'fits_signed32_operand':bool(np.abs(b+sign*t).max()<=2**31-1),
               'fits_unsigned32_product':bool(product.min()>=0 and product.max()<2**32)}
        break
    results.append(found or {'word':row['word'],'status':'NO_INTEGER_SLOPE_FOUND_IN_FIRST16','sign':sign,'q':q})
out={'results':results,'input_sha256':hashlib.sha256((RT/'sigmoid-core.bin').read_bytes()).hexdigest(),
     'limits':['only7 already-surviving positive sigmoid cells','wide product is evaluated exactly; no intermediate truncation',
               'no target codegen or retired-instruction evidence','integer fit is not proof of5x or broad domain coverage']}
(ROOT/'factor-survivors.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps(out,indent=2))
