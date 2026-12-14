"""Pack residue subsequences of each 2^14-word core cell for exact screening."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('output',type=Path)
p.add_argument('--shift',type=int,required=True);p.add_argument('--cell-bits',type=int,default=14)
p.add_argument('--skip-binade-crossings',action='store_true');a=p.parse_args()
x=np.memmap(a.input,dtype='<u4',mode='r');period=1<<a.shift;n=1<<a.cell_bits
cells=x.reshape(-1,n);included=list(range(len(cells)))
if a.skip_binade_crossings:
    included=[i for i,c in enumerate(cells) if (int(c.min())>>23)==(int(c.max())>>23)]
    cells=cells[included]
y=cells.reshape(-1,n//period,period).transpose(0,2,1)
y.tofile(a.output)
info={'source':str(a.input),'source_sha256':hashlib.sha256(a.input.read_bytes()).hexdigest(),
      'packed':str(a.output),'packed_sha256':hashlib.sha256(a.output.read_bytes()).hexdigest(),
      'original_core_word_start':'3f000000','original_cell_bits':a.cell_bits,'period':period,
      'subsequence_bits':a.cell_bits-a.shift,'original_cells':len(x)//n,
      'included_original_cells':included,'skipped_original_cells':[i for i in range(len(x)//n) if i not in included],
      'mapping':f'packed row r_total = packed_cell*period + residue; original_cell=included_original_cells[packed_cell]; point j maps to original word 0x3f000000+original_cell*{n}+residue+j*period',
      'warning':'word labels in fixed_curvature output index the packed order; use the mapping for actual binary32 inputs'}
a.output.with_suffix('.layout.json').write_text(json.dumps(info,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in info.items() if k!='included_original_cells'},indent=2))
