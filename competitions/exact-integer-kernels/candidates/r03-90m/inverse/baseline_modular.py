"""Check modular lifting after ANY integer affine baseline on each residue.

This permits independently chosen baseline slopes on every residue, a
relaxation of fixed-period shift/add baseline implementations.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('data',type=Path);p.add_argument('summary',type=Path);p.add_argument('output',type=Path)
p.add_argument('--period',type=int,default=16);a=p.parse_args();period=a.period
data=np.memmap(a.data,dtype='<u4',mode='r');rows=list(csv.DictReader(a.summary.open()));n=16384;m=n//period;t=np.arange(m,dtype=np.int64)
assert len(rows)==len(data)//m
records=[]
for cell in range(len(data)//n):
    witness=None;tested=[]
    for r in range(period):
        row=rows[cell*period+r]
        if row['verdict']!='NO_DYADIC_CURVATURE':continue
        y=data[cell*n+r:(cell+1)*n:period].astype(np.int64);delta=np.diff(y)
        lower=int(delta.min());upper=int(delta.max());d2=int(np.abs(np.diff(delta)).max())
        spans=[int(np.ptp(y-slope*t)) for slope in range(lower,upper+1)]
        # Outside [min delta,max delta], the residual is monotone with step
        # magnitude >=1; its span is therefore at least m-1.
        inside=min(spans);span_lower=min(inside,m-1)
        qmax=((1<<32)//(span_lower+1)).bit_length()-1
        bound=(d2+2)*(1<<qmax)-2
        trial={'residue':r,'packed_word':row['word'],'slope_range':[lower,upper],
               'minimum_span_within_range':inside,'outside_range_span_lower_bound':m-1,
               'global_residual_span_lower_bound':span_lower,'maximum_final_shift':qmax,
               'second_difference_bound':d2,'modular_lifting_bound':bound}
        tested.append(trial)
        if bound<(1<<31):witness=trial;break
    records.append({'cell_word':f'{0x3f000000+cell*n:08x}',
                    'verdict':'EXCLUDED_EVEN_WITH_INDEPENDENT_INTEGER_BASELINES' if witness else 'UNRESOLVED',
                    'witness':witness,'tested_residues':tested})
out={'period':period,'original_cells':len(records),'excluded_cells':sum(r['witness'] is not None for r in records),
     'unresolved_cells':sum(r['witness'] is None for r in records),'records':records,
     'data_sha256':hashlib.sha256(a.data.read_bytes()).hexdigest(),
     'summary_sha256':hashlib.sha256(a.summary.read_bytes()).hexdigest(),
     'scope':'ordinary nonwrapping integer affine baseline per residue plus a modulo2^32 quadratic quotient with signed-power-of-two raw curvature',
     'limits':['period and cell size are fixed','wrapped baselines with a changing integer lift are outside scope','independently real/nonintegral baseline slopes require a larger residue period',
               'unresolved does not mean a candidate exists','no retired-instruction or official correctness gate claim']}
a.output.write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in out.items() if k!='records'},indent=2))
