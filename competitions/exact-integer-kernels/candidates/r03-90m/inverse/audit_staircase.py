"""Audit every rejection of the bounded one-32-bit-product staircase search."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('data',type=Path);p.add_argument('witness',type=Path);p.add_argument('output',type=Path)
a=p.parse_args();data=np.memmap(a.data,dtype='<u4',mode='r');seen=set();count=0;stages={}
for row in csv.DictReader(a.witness.open()):
    word=int(row['word'],16);q,s,r,stage,li,lj,ui,uj=[int(row[k]) for k in ('q','s','r','stage','li','lj','ui','uj')]
    assert 16<=q<=20 and 6<=s<=12 and 0<=r<1<<s
    assert 0<=li<lj<16384 and 0<=ui<uj<16384
    cell=(word-0x3f000000)//16384;assert cell%128==0
    key=(cell,q,s,r);assert key not in seen;seen.add(key)
    def residual(i):
        h=i*((r-i)//(1<<s))
        return (int(data[cell*16384+i])-int(data[cell*16384]))*(1<<q)-h
    lower_n=residual(lj)-residual(li)-(1<<q);upper_n=residual(uj)-residual(ui)+(1<<q)
    assert lower_n*(uj-ui)>upper_n*(lj-li)
    stages[str(stage)]=stages.get(str(stage),0)+1;count+=1
assert count==8*sum(1<<s for s in range(6,13))*5
out={'status':'PASS','exact_rejection_witnesses':count,'sampled_cells':8,'stages':stages,
     'q_range':[16,20],'s_range':[6,12],'all_residue_offsets_checked':True,
     'data_sha256':hashlib.sha256(a.data.read_bytes()).hexdigest(),
     'witness_sha256':hashlib.sha256(a.witness.read_bytes()).hexdigest(),
     'scope':'base+floor((u*floor((B-u)/2^s)+C)/2^q), B>=u; q,s ranges above, cell stride128',
     'limits':['bounded search on8 central cells, not all algorithms or all parameter widths','free real quotient slope/intercept in rejection proof relax integer B/C']}
a.output.write_text(json.dumps(out,indent=2),encoding='utf-8');print(json.dumps(out,indent=2))
