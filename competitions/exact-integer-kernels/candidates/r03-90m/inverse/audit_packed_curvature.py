"""Check packed word mapping and summarize reviewed wrapped-staircase premises."""
import argparse,csv,hashlib,json
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('layout',type=Path);p.add_argument('summary',type=Path)
p.add_argument('modular',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
layout=json.loads(a.layout.read_text());mod=json.loads(a.modular.read_text());period=layout['period']
source=Path(layout['source']);packed_path=Path(layout['packed'])
src=np.memmap(source,dtype='<u4',mode='r');packed=np.memmap(packed_path,dtype='<u4',mode='r')
n=1<<layout['original_cell_bits'];m=n//period;included=layout.get('included_original_cells',list(range(len(src)//n)))
rows=list(csv.DictReader(a.summary.open()));assert len(rows)==len(included)*period
assert len(packed)==len(included)*n and m>=5 and mod['period']==period
records=[];checked=0
for packed_cell,original_cell in enumerate(included):
    bad=[]
    for residue in range(period):
        expected=src[original_cell*n+residue:(original_cell+1)*n:period]
        actual=packed[packed_cell*n+residue*m:packed_cell*n+(residue+1)*m]
        assert np.array_equal(expected,actual);checked+=len(actual)
        row=rows[packed_cell*period+residue]
        if row['verdict']=='NO_DYADIC_CURVATURE':bad.append(residue)
    bound=mod['cells'][original_cell]['maximum_residue_second_difference_bound']
    extended_premise=2*bound<(1<<32)//period
    records.append({'original_cell':original_cell,'cell_word':f'{0x3f000000+original_cell*n:08x}',
                    'infeasible_residue_count':len(bad),'first_infeasible_residue':bad[0] if bad else None,
                    'maximum_residue_lifting_bound':bound,'wrapped_staircase_premise':extended_premise,
                    'excluded_wrapped_staircase':bool(bad) and extended_premise})
out={'status':'PASS','period':period,'mapped_words_checked':checked,'included_original_cells':len(included),
     'skipped_original_cells':layout.get('skipped_original_cells',[]),
     'cells_excluded_by_unwrapped_residue_test':sum(bool(r['infeasible_residue_count']) for r in records),
     'cells_with_wrapped_staircase_premise':sum(r['wrapped_staircase_premise'] for r in records),
     'cells_excluded_wrapped_staircase':sum(r['excluded_wrapped_staircase'] for r in records),
     'maximum_lifting_bound':max(r['maximum_residue_lifting_bound'] for r in records),
     'strict_twice_bound_limit':(1<<32)//period,'records':records,
     'hashes':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (a.layout,a.summary,a.modular,source,packed_path)},
     'scope':'product of two shifted wrapped affine operands; slopes zero or signed powers of two; each inner shift <= log2(period); constant output offset; SHIFTED_PRODUCT.md',
     'limits':['necessary family obstruction only; not arbitrary program impossibility','a separate exact coefficient audit is required']}
a.output.write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in out.items() if k!='records'},indent=2))
