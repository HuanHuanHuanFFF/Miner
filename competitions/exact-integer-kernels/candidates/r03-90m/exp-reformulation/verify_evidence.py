"""Verify retained correction bytes, delta reconstruction and source receipts."""
import hashlib,json,re,zlib
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=Path.cwd().resolve()

def chunks(path):
    decoder=zlib.decompressobj()
    with path.open('rb') as file:
        while raw:=file.read(65536):
            while raw:
                out=decoder.decompress(raw,1<<20)
                if out:yield out
                raw=decoder.unconsumed_tail
        out=decoder.flush()
        if out:yield out
    assert decoder.eof and not decoder.unused_data,path

def main():
    checks=[]
    for tag in ('','q32-'):
        report=json.loads((HERE/f'canonical-{tag}correction-results.json').read_text())
        for record in report['results']:
            degree=record['degree'];prefix=f'canonical-{tag}degree{degree}'
            for delta in (False,True):
                file=HERE/(prefix+('-delta' if delta else '')+'.zlib')
                compressed=hashlib.sha256(file.read_bytes()).hexdigest()
                assert compressed==record['delta_zlib_sha256' if delta else 'zlib_sha256']
                h=hashlib.sha256();total=0;previous=0;pending=b''
                for block in chunks(file):
                    if delta:
                        block=pending+block
                        size=len(block)&~3
                        pending=block[size:];block=block[:size]
                        if not block:continue
                        values=np.cumsum(np.frombuffer(block,dtype='<i4'),dtype=np.int64)+previous
                        previous=int(values[-1]);block=values.astype('<i4').tobytes()
                    h.update(block);total+=len(block)
                assert not pending
                assert total==4*record['count'] and h.hexdigest()==record['raw_sha256']
                checks.append({'path':file.name,'status':'PASS','uncompressed_bytes':total,
                               'reconstructed_raw_sha256':h.hexdigest()})
    source_pairs={
      'canonical-q32-generation.json':'.runtime/eik-r03-exp/canonical-q32.c',
      'value-table-generation.json':'.runtime/eik-r03-exp/value-tables.c',
      'integer-lookup-prepare.json':'.runtime/eik-r03-exp/integer-value-tables.c',
      'integer-lookup-probe.json':'.runtime/eik-r03-exp/integer-canonical-lookup.c',
      'integer-lookup-entry.json':'.runtime/eik-r03-exp/integer-canonical-entry.c',
      'fused-generation.json':'.runtime/eik-r03-exp/fused.c',
      'fused-single-generation.json':'.runtime/eik-r03-exp/fused-single.c',
      'fused-unsigned-generation.json':'.runtime/eik-r03-exp/fused-unsigned.c'}
    for receipt,relative in source_pairs.items():
        info=json.loads((HERE/receipt).read_text());raw=(ROOT/relative).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==info['source_sha256'],receipt
        if 'logical_lf_sha256' in info:
            assert hashlib.sha256(raw.replace(b'\r\n',b'\n')).hexdigest()==info['logical_lf_sha256']
        checks.append({'path':relative,'status':'PASS','raw_sha256':info['source_sha256']})
    for file in HERE.glob('*value-table-h*-p*.bin'):
        h,p=map(int,re.search(r'-h(\d+)-p(\d+)\.bin$',file.name).groups())
        assert file.stat().st_size==(1<<(h+p-2))
        checks.append({'path':file.name,'status':'PASS','bytes':file.stat().st_size})
    out={'status':'PASS','checks':checks,
         'limits':['Artifact integrity and reconstruction checks only; not correctness or target-score certification.']}
    (HERE/'evidence-verification.json').write_text(json.dumps(out,indent=2))
    print(json.dumps({'status':'PASS','checks':len(checks)},indent=2))

if __name__=='__main__':main()
