"""Pack residue-zero witnesses; exclude output-binade kinks explicitly."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('output',type=Path)
p.add_argument('--period',type=int,required=True);p.add_argument('--cell-bits',type=int,default=14)
a=p.parse_args();src=np.memmap(a.source,dtype='<u4',mode='r');n=1<<a.cell_bits
keep=[];excluded=[]
with a.output.open('wb') as f:
    for cell in range(len(src)//n):
        y=src[cell*n:(cell+1)*n]
        if int(y[0])>>23 != int(y[-1])>>23:excluded.append(cell);continue
        y[::a.period].tofile(f);keep.append(cell)
packed=np.memmap(a.output,dtype='<u4',mode='r');m=n//a.period
for j,cell in enumerate(keep):assert np.array_equal(packed[j*m:(j+1)*m],src[cell*n:(cell+1)*n:a.period])
out={'source':str(a.source),'source_sha256':hashlib.sha256(a.source.read_bytes()).hexdigest(),
     'packed':str(a.output),'packed_sha256':hashlib.sha256(a.output.read_bytes()).hexdigest(),
     'period':a.period,'residue':0,'original_cell_bits':a.cell_bits,'subsequence_bits':(m.bit_length()-1),
     'kept_original_cells':keep,'excluded_output_binade_kink_cells':excluded,'all_packed_words_mapping_check':'PASS',
     'mapping':f'packed row j corresponds to kept_original_cells[j]; word at row index i = 0x3f000000+cell*{n}+i*period'}
a.output.with_suffix('.layout.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in out.items() if k!='kept_original_cells'},indent=2))
