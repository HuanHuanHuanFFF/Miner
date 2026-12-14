"""Verify numerical premises of the modular-quadratic lifting lemma."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('data',type=Path);p.add_argument('output',type=Path)
p.add_argument('--period',type=int,default=1);a=p.parse_args();period=a.period
data=np.memmap(a.data,dtype='<u4',mode='r');n=16384;M=1<<32;rows=[]
for cell in range(len(data)//n):
    minimum_span=M;maximum_q=0;maximum_second=0;maximum_bound=0
    for residue in range(period):
        y=data[cell*n+residue:(cell+1)*n:period].astype(np.int64)
        span=int(y.max()-y.min());q=(M//(span+1)).bit_length()-1
        d2=int(np.abs(np.diff(y,n=2)).max());bound=(d2+2)*(1<<q)-2
        assert bound<M//2
        minimum_span=min(minimum_span,span);maximum_q=max(maximum_q,q)
        maximum_second=max(maximum_second,d2);maximum_bound=max(maximum_bound,bound)
    rows.append({'cell_word':f'{0x3f000000+cell*n:08x}','minimum_output_span':minimum_span,
                 'maximum_possible_final_shift':maximum_q,'maximum_output_second_difference':maximum_second,
                 'maximum_residue_second_difference_bound':maximum_bound})
out={'status':'PASS','modulus':M,'period':period,'original_cells':len(rows),
     'minimum_output_span':min(r['minimum_output_span'] for r in rows),
     'maximum_possible_final_shift':max(r['maximum_possible_final_shift'] for r in rows),
     'maximum_output_second_difference':max(r['maximum_output_second_difference'] for r in rows),
     'maximum_residue_second_difference_bound':max(r['maximum_residue_second_difference_bound'] for r in rows),
     'unique_centered_residue_limit':M//2,'data_sha256':hashlib.sha256(a.data.read_bytes()).hexdigest(),
     'cells':rows,'scope':'constant-offset final quotient of a quadratic modulo2^32; residue restrictions allow fixed input floors',
     'limits':['does not cover arbitrary bitwise extraction or an independently varying output baseline',
               'the dyadic exclusion conclusion requires raw quadratic coefficient0 or a signed power of two']}
a.output.write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in out.items() if k!='cells'},indent=2))
