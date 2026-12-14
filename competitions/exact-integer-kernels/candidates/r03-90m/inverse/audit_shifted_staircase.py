"""Independently audit integer-offset elimination in shifted staircase search."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('data',type=Path);p.add_argument('witness',type=Path);p.add_argument('output',type=Path)
p.add_argument('--cell',type=int,required=True);a=p.parse_args();data=np.memmap(a.data,dtype='<u4',mode='r');ys=data[a.cell*16384:(a.cell+1)*16384]
states={};count=0
for row in csv.DictReader(a.witness.open()):
    q,s,r,A,li,lj,ui,uj=[int(row[k]) for k in ('q','s','r','A','li','lj','ui','uj')]
    assert 16<=q<=20 and 6<=s<=10 and 0<=r<1<<s
    assert 0<=li<lj<16384 and 0<=ui<uj<16384
    key=(q,s,r);lo,hi=states.get(key,(-16384,16384));assert lo<=A<=hi
    assert A==lo+(hi-lo)//2
    def h(i):return (r-i)//(1<<s)
    dl=lj-li;du=uj-ui;Q=1<<q
    bl=Q*(int(ys[lj])-int(ys[li])-1)-(lj*h(lj)-li*h(li))
    bu=Q*(int(ys[uj])-int(ys[ui])+1)-(uj*h(uj)-ui*h(ui))
    B=bl*du-bu*dl;C=(h(lj)-h(li))*du-(h(uj)-h(ui))*dl
    assert B>A*C
    if C>0:lo=max(lo,-((-B)//C))
    elif C<0:hi=min(hi,(-B)//(-C))
    else:lo,hi=1,0
    states[key]=(lo,hi);count+=1
assert len(states)==5*sum(1<<s for s in range(6,11))
assert all(lo>hi for lo,hi in states.values())
out={'status':'PASS','cell_index':a.cell,'cell_word':f'{0x3f000000+a.cell*16384:08x}',
     'configurations_excluded':len(states),'offset_cut_witnesses':count,'A_range':[-16384,16384],
     'q_range':[16,20],'s_range':[6,10],'all_inner_residue_offsets_checked':True,
     'data_sha256':hashlib.sha256(a.data.read_bytes()).hexdigest(),
     'witness_sha256':hashlib.sha256(a.witness.read_bytes()).hexdigest(),
     'scope':'base+floor(((u+A)*floor((B-u)/2^s)+C)/2^q), B>=u; integer A in stated range',
     'limits':['bounded parameter family and one stated input cell','K=floor(B/2^s) and intercept were relaxed to real numbers for exclusion','no general-program or overall-score impossibility claim']}
a.output.write_text(json.dumps(out,indent=2),encoding='utf-8');print(json.dumps(out,indent=2))
