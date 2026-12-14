"""Preserve exact research receipts, certificates, and reproducibility hashes."""
import datetime
import gzip
import hashlib
import json
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parent
RUNTIME=ROOT.parents[4]/'.runtime'/'eik-r03-inverse'
OUT=ROOT/'evidence';OUT.mkdir(exist_ok=True)
assert hashlib.sha256(Path('E:/Download/entry.c').read_bytes()).hexdigest()=='88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3'
items=[]
for name in ('sigmoid-positive','sigmoid-negative','tanh-positive','exp-negative'):
    for suffix in ('lines.json','audit.json'):
        p=RUNTIME/f'{name}-{suffix}';q=OUT/p.name;shutil.copyfile(p,q)
    p=RUNTIME/f'{name}-lines.csv';raw=p.read_bytes();q=OUT/(p.name+'.gz')
    with q.open('wb') as f:
        with gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0) as z:z.write(raw)
    items.append({'raw_name':p.name,'raw_bytes':len(raw),'raw_sha256':hashlib.sha256(raw).hexdigest(),
                  'compressed_name':q.name,'compressed_bytes':q.stat().st_size,'compressed_sha256':hashlib.sha256(q.read_bytes()).hexdigest()})
for name in ('sigmoid-tail-check.json','tanh-tail-check.json','tail-thresholds-audit.json'):
    shutil.copyfile(RUNTIME/name,OUT/name)
for p in sorted(RUNTIME.glob('*.csv')):
    if p.name in {f'{name}-lines.csv' for name in ('sigmoid-positive','sigmoid-negative','tanh-positive','exp-negative')} or p.name.startswith('loop-check'):continue
    raw=p.read_bytes();q=OUT/(p.name+'.gz')
    with q.open('wb') as f:
        with gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0) as z:z.write(raw)
    items.append({'raw_name':p.name,'raw_bytes':len(raw),'raw_sha256':hashlib.sha256(raw).hexdigest(),
                  'compressed_name':q.name,'compressed_bytes':q.stat().st_size,'compressed_sha256':hashlib.sha256(q.read_bytes()).hexdigest()})
for p in sorted(RUNTIME.glob('*.json')):
    shutil.copyfile(p,OUT/p.name)
hashes=[]
for p in sorted(ROOT.glob('*')):
    if p.is_file() and p.name!='evidence-manifest.json':
        hashes.append({'path':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
for p in sorted(OUT.glob('*.json')):
    hashes.append({'path':'evidence/'+p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
for p in (Path('E:/Download/entry.c'),ROOT.parents[4]/'.runtime/eik-r01/template.c',ROOT.parents[4]/'.runtime/eik-r01/eik.h'):
    hashes.append({'external_reproduction_input':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
result={'created_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'certificates':items,'files':hashes}
(ROOT/'evidence-manifest.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps({'certificates':len(items),'compressed_bytes':sum(x['compressed_bytes'] for x in items),'files':len(hashes)}))
