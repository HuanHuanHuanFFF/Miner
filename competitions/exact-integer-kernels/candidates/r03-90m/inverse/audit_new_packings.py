"""Independently compare every packed residue word with the original source."""
import hashlib,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent;RT=ROOT.parents[4]/'.runtime/eik-r03-inverse';records=[]
for name in ('sigmoid-quarter-allp16','tanh-quarter-allp16','sigmoid-residue256','tanh-residue256-fixedbinade'):
    lp=RT/(name+'.layout.json');meta=json.loads(lp.read_text());source=Path(meta['source']);packedpath=Path(meta['packed'])
    src=np.memmap(source,dtype='<u4',mode='r');packed=np.memmap(packedpath,dtype='<u4',mode='r')
    n=1<<meta['original_cell_bits'];period=meta['period'];m=n//period
    included=meta.get('included_original_cells',list(range(len(src)//n)));assert len(packed)==n*len(included)
    count=0
    for pc,oc in enumerate(included):
        for r in range(period):
            assert np.array_equal(src[oc*n+r:(oc+1)*n:period],packed[pc*n+r*m:pc*n+(r+1)*m]);count+=m
    records.append({'name':name,'status':'PASS','words_checked':count,'period':period,'original_cell_bits':meta['original_cell_bits'],
                    'skipped_original_cells':meta.get('skipped_original_cells',[]),
                    'hashes':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (lp,source,packedpath)}})
out={'status':'PASS','total_words_checked':sum(r['words_checked'] for r in records),'records':records}
(ROOT/'new-packing-audit.json').write_text(json.dumps(out,indent=2),encoding='utf-8');print(json.dumps(out,indent=2))
