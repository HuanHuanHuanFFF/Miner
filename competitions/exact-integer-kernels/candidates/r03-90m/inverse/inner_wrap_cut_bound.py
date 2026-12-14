"""Necessary wrap-count changes from disjoint quarter-cell obstructions."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('layout',type=Path)
p.add_argument('summary',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
layout=json.loads(a.layout.read_text());assert layout['original_cell_bits']==12 and layout['period']==16
data=np.memmap(a.source,dtype='<u4',mode='r');summary=list(csv.DictReader(a.summary.open()));ids=layout['kept_original_cells'];assert len(ids)==len(summary)
quarters={};maximum_bound=0
for cell,row in zip(ids,summary):
    y=data[cell*4096:(cell+1)*4096:16].astype(np.int64);span=int(np.ptp(y));q=((1<<32)//(span+1)).bit_length()-1
    d2=int(np.abs(np.diff(y,n=2)).max());bound=(d2+2)*(1<<q)-2;assert bound<1<<31
    maximum_bound=max(maximum_bound,bound)
    quarters[cell]=row['verdict']=='NO_DYADIC_CURVATURE'
parents=[]
for parent in range(len(data)//16384):
    bad=[q for q in range(4) if quarters.get(parent*4+q,False)]
    parents.append({'word':f'{0x3f000000+parent*16384:08x}','disjoint_bad_quarters':bad,'minimum_inner_wrap_changes':len(bad)})
out={'original_cells':len(parents),'quarter_cells_tested':len(ids),
     'skipped_output_binade_kink_quarters':layout['excluded_output_binade_kink_cells'],
     'bad_quarter_histogram':{str(n):sum(r['minimum_inner_wrap_changes']==n for r in parents) for n in range(5)},
     'excluded_with_at_most_one_inner_wrap':sum(r['minimum_inner_wrap_changes']>=2 for r in parents),
     'excluded_with_at_most_two_inner_wraps':sum(r['minimum_inner_wrap_changes']>=3 for r in parents),
     'excluded_with_at_most_three_inner_wraps':sum(r['minimum_inner_wrap_changes']>=4 for r in parents),
     'maximum_modular_lifting_bound':maximum_bound,'unique_centered_residue_limit':1<<31,
     'source_sha256':hashlib.sha256(a.source.read_bytes()).hexdigest(),
     'summary_sha256':hashlib.sha256(a.summary.read_bytes()).hexdigest(),'parents':parents,
     'scope':'on every no-wrap sector, period16 restriction has pure signed-dyadic quadratic curvature and a constant final offset',
     'limits':['counts wrap changes, not arbitrary program branches','a pre-shift operand of slope+/-1 wraps at most once over a2^14-word cell',
               'large slopes can cause more wrap changes and are not excluded by the one-wrap claim','not a universal modular-program bound']}
a.output.write_text(json.dumps(out,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in out.items() if k!='parents'},indent=2))
