"""Affine-piece-count obstruction for one fixed staircase operand."""
import csv
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent;RT=ROOT.parents[4]/'.runtime/eik-r03-inverse';out=[]
for name in ('sigmoid','tanh'):
    p=RT/f'{name}-cell-affine.csv';rows=list(csv.DictReader(p.open()));n=16384
    out.append({'function':name,'cells':len(rows),'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
                'shifts':[{'s':s,'period':1<<s,'maximum_staircase_affine_blocks':n//(1<<s)+1,
                           'excluded_cells':sum(int(r['minimum_affine_pieces'])>n//(1<<s)+1 for r in rows)} for s in range(6,14)],
                'scope':'one shifted operand has at most N/2^s+1 constant blocks, independent of its offset',
                'limits':['necessary condition only','no arbitrary varying output baseline','modular output needs the affine-lifting premise, satisfied for final shifts<=20 in these cores']})
(ROOT/'staircase-block-bound.json').write_text(json.dumps(out,indent=2),encoding='utf-8');print(json.dumps(out,indent=2))
