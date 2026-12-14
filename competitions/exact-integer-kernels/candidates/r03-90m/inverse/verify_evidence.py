"""Verify archived raw bytes and all manifest file hashes without rebuilding probes."""
import gzip,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
manifest=ROOT/'evidence-manifest.json';data=json.loads(manifest.read_text());raw_bytes=0
for row in data['certificates']:
    p=ROOT/'evidence'/row['compressed_name'];compressed=p.read_bytes();raw=gzip.decompress(compressed)
    assert len(compressed)==row['compressed_bytes'] and hashlib.sha256(compressed).hexdigest()==row['compressed_sha256']
    assert len(raw)==row['raw_bytes'] and hashlib.sha256(raw).hexdigest()==row['raw_sha256'];raw_bytes+=len(raw)
for row in data['files']:
    p=Path(row['external_reproduction_input']) if 'external_reproduction_input' in row else ROOT/row['path']
    raw=p.read_bytes();assert len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],str(p)
print(json.dumps({'status':'PASS','certificates':len(data['certificates']),'archived_raw_bytes':raw_bytes,
                  'files_checked':len(data['files']),'manifest_sha256':hashlib.sha256(manifest.read_bytes()).hexdigest()}))
