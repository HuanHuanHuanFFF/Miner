"""Inner-wrap cut bound using every period16 residue in disjoint quarters."""
import argparse,csv,hashlib,json
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('summary',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
src=np.memmap(a.source,dtype='<u4',mode='r');rows=list(csv.DictReader(a.summary.open()));assert len(rows)==len(src)//256
bad={};maximum=0
for quarter in range(len(src)//4096):
    for residue,row in enumerate(rows[quarter*16:(quarter+1)*16]):
        if row['verdict']!='NO_DYADIC_CURVATURE':continue
        y=src[quarter*4096+residue:(quarter+1)*4096:16].astype(np.int64)
        span=int(np.ptp(y));q=((1<<32)//(span+1)).bit_length()-1;d2=int(np.abs(np.diff(y,n=2)).max());bound=(d2+2)*(1<<q)-2
        assert bound<1<<31;maximum=max(maximum,bound)
        bad[quarter]={'residue':residue,'packed_word':row['word'],'lifting_bound':bound};break
parents=[]
for c in range(len(src)//16384):
    b=[{'quarter':j,**bad[c*4+j]} for j in range(4) if c*4+j in bad]
    parents.append({'word':f'{0x3f000000+c*16384:08x}','bad_quarter_witnesses':b,'minimum_inner_wrap_changes':len(b)})
out={'original_cells':len(parents),'quarter_cells':len(src)//4096,'bad_quarter_count':len(bad),
     'histogram':{str(n):sum(r['minimum_inner_wrap_changes']==n for r in parents) for n in range(5)},
     'excluded_at_most_one_wrap':sum(r['minimum_inner_wrap_changes']>=2 for r in parents),
     'excluded_at_most_two_wraps':sum(r['minimum_inner_wrap_changes']>=3 for r in parents),
     'excluded_at_most_three_wraps':sum(r['minimum_inner_wrap_changes']>=4 for r in parents),
     'maximum_lifting_bound':maximum,'source_sha256':hashlib.sha256(a.source.read_bytes()).hexdigest(),
     'summary_sha256':hashlib.sha256(a.summary.read_bytes()).hexdigest(),'parents':parents,
     'scope':'piecewise sectors with pure signed-dyadic curvature on period16 residues and constant final offset',
     'limits':['every bad quarter requires an interior wrap-count change; disjoint quarters require distinct changes',
               'one slope+/-1 pre-shift affine operand can cause at most one wrap change per2^14-word cell',
               'large slopes or additional branches can cause more changes and are outside the corresponding count bound',
               'necessary conditions only, not general impossibility']}
a.output.write_text(json.dumps(out,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in out.items() if k!='parents'},indent=2))
