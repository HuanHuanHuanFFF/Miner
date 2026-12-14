"""Audit packed residue mappings and affine residue certificates independently."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent;RT=ROOT.parents[4]/'.runtime/eik-r03-inverse'
result={'packing':[],'affine_certificates':[]}
for name in ('sigmoid','tanh'):
    path=RT/f'{name}-core.bin';src=np.memmap(path,dtype='<u4',mode='r')
    for shift in (1,4):
        packed_path=RT/f'{name}-residue{shift}.bin';packed=np.memmap(packed_path,dtype='<u4',mode='r')
        period=1<<shift;n=16384;m=n//period
        for cell in range(len(src)//n):
            for residue in range(period):
                expected=src[cell*n+residue:(cell+1)*n:period]
                actual=packed[cell*n+residue*m:cell*n+(residue+1)*m]
                assert np.array_equal(expected,actual)
        result['packing'].append({'function':name,'period':period,'words_checked':len(src),'status':'PASS',
                                  'source_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                                  'packed_sha256':hashlib.sha256(packed_path.read_bytes()).hexdigest()})
    cp=ROOT/f'{name}-residue256-affine.json';cert=json.loads(cp.read_text());period=cert['period'];bad=good=points=0
    for row in cert['records']:
        start=int(row['cell_word'],16)-0x3f000000
        if row['verdict']=='INFEASIBLE':
            residue=row['residue'];ys=[int(v) for v in src[start+residue:start+16384:period]]
            ln,ld,li,lj=row['lower'];un,ud,ui,uj=row['upper']
            assert ld==lj-li and ud==uj-ui
            assert ln==ys[lj]-ys[li]-1 and un==ys[uj]-ys[ui]+1
            assert [ys[li],ys[lj],ys[ui],ys[uj]]==row['witness_values']
            assert ln*ud>un*ld;bad+=1
        else:
            assert len(row['residues'])==period
            for r,part in enumerate(row['residues']):
                assert r==part['residue'];ys=[int(v) for v in src[start+r:start+16384:period]]
                ln,ld=part['slope_num'],part['slope_den'];bl,bh=part['twice_intercept_scaled_interval']
                assert bl<=bh
                for i,y in enumerate(ys):
                    assert bl>=2*y*ld-ld-2*ln*i
                    assert bh<=2*y*ld+ld-2*ln*i
                points+=len(ys)
            good+=1
    assert bad==cert['excluded_cells'] and good==cert['surviving_cells'] and bad+good==1024
    result['affine_certificates'].append({'function':name,'period':period,'rejected_cells_checked':bad,
                                         'passing_cells_checked':good,'feasible_points_checked':points,'status':'PASS',
                                         'certificate_sha256':hashlib.sha256(cp.read_bytes()).hexdigest()})
(ROOT/'residue-data-audit.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
