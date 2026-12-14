"""Combine independently necessary residue-family conditions per original cell."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('summary',type=Path);p.add_argument('output',type=Path)
p.add_argument('--shift',type=int,required=True);a=p.parse_args();period=1<<a.shift
rows=list(csv.DictReader(a.summary.open()));assert len(rows)%period==0
out=[]
for c in range(len(rows)//period):
    group=rows[c*period:(c+1)*period]
    good=sum(r['verdict']=='FEASIBLE_CLOSED_STRIPS' for r in group)
    lo=max(F(int(r['lower_num']),int(r['lower_den'])) for r in group)
    hi=min(F(int(r['upper_num']),int(r['upper_den'])) for r in group)
    any_common=lo<=0<=hi or any(lo<=F(s,1<<q)<=hi for q in range(66) for s in (-1,1))
    out.append({'cell_word':f'{0x3f000000+c*16384:08x}','feasible_residues':good,
                'independent_residue_pass':good==period,'common_curvature_not_excluded':any_common,
                'necessary_screen_survivor':good==period and any_common})
result={'period':period,'original_cells':len(out),'all_residues_feasible':sum(r['independent_residue_pass'] for r in out),
        'at_least_one_residue_infeasible':sum(not r['independent_residue_pass'] for r in out),
        'common_curvature_screen_survivors':sum(r['necessary_screen_survivor'] for r in out),
        'summary_sha256':hashlib.sha256(a.summary.read_bytes()).hexdigest(),'cells':out,
        'limits':['necessary condition only; residue slopes/intercepts are independently free',
                  'models whose restriction to every residue is a signed-dyadic quadratic, with only final rounding',
                  'does not cover data-dependent shifts, modular wrap inside residue subsequences, or arbitrary programs']}
a.output.write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='cells'},indent=2))
