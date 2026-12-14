"""Find exact affine obstructions in power-of-two residue subsequences.

For a rejected original cell, only one residue and two conflicting slope
constraints are needed. Passing residues are checked using every pair.
"""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import time
import numpy as np

def line(ys):
    lower=(-10**30,1,0,0);upper=(10**30,1,0,0)
    for j in range(1,len(ys)):
        for i in range(j):
            d=j-i;dy=ys[j]-ys[i];ln=dy-1;un=dy+1
            if ln*lower[1]>lower[0]*d:lower=(ln,d,i,j)
            if un*upper[1]<upper[0]*d:upper=(un,d,i,j)
        if lower[0]*upper[1]>upper[0]*lower[1]:
            return {'verdict':'INFEASIBLE','lower':lower,'upper':upper,
                    'witness_values':[ys[lower[2]],ys[lower[3]],ys[upper[2]],ys[upper[3]]]}
    # Independently check the proposed rational line at every point.
    ln,ld,_,_=lower
    blo=max(2*y*ld-ld-2*ln*i for i,y in enumerate(ys))
    bhi=min(2*y*ld+ld-2*ln*i for i,y in enumerate(ys))
    assert blo<=bhi
    return {'verdict':'FEASIBLE','slope_num':ln,'slope_den':ld,
            'twice_intercept_scaled_interval':[blo,bhi]}

def main():
    p=argparse.ArgumentParser();p.add_argument('data',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--period',type=int,default=256);a=p.parse_args();period=a.period
    assert period&(period-1)==0 and period<=4096
    data=np.memmap(a.data,dtype='<u4',mode='r');n=16384;records=[];examined=0;start=time.perf_counter()
    for cell in range(len(data)//n):
        passing=[];bad=None
        for r in range(period):
            ys=[int(v) for v in data[cell*n+r:(cell+1)*n:period]];cert=line(ys);examined+=1
            if cert['verdict']=='INFEASIBLE':
                bad={'cell_word':f'{0x3f000000+cell*n:08x}','residue':r,**cert};break
            passing.append({'residue':r,**cert})
        records.append(bad or {'cell_word':f'{0x3f000000+cell*n:08x}',
                               'verdict':'ALL_RESIDUES_FEASIBLE','residues':passing})
    out={'period':period,'original_cells':len(records),'examined_residues':examined,
         'excluded_cells':sum(r['verdict']=='INFEASIBLE' for r in records),
         'surviving_cells':sum(r['verdict']=='ALL_RESIDUES_FEASIBLE' for r in records),
         'source_sha256':hashlib.sha256(a.data.read_bytes()).hexdigest(),
         'wall_seconds':time.perf_counter()-start,'records':records,
         'mapping':'word=cell_word+residue+period*subsequence_index',
         'limits':['necessary modular/staircase screen, not a complete algorithm synthesis',
                   'output values are public #50 integers; rounded affine strips are relaxed closed intervals']}
    a.output.write_text(json.dumps(out,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in out.items() if k!='records'},indent=2))
if __name__=='__main__':main()
