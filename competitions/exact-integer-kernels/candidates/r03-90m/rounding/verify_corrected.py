"""Frozen local replay of the corrected covered-domain fragment."""
import ctypes,hashlib,json,pathlib,time
import numpy as np
R=pathlib.Path(__file__).resolve().parent
T=R.parents[4]/'.runtime'/'eik-r03-rounding'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def get(path,name):
    lib=ctypes.CDLL(str(path.resolve()));f=getattr(lib,name)
    f.argtypes=[ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p];f.restype=None
    return f
def main():
    ref=get(T/'parent-r.dll','oracle_bulk');cand=get(T/'corrected.dll','corrected_bulk')
    n=1<<19;a=[np.empty(n,dtype=np.uint32) for _ in range(3)];b=[np.empty(n,dtype=np.uint32) for _ in range(3)]
    ah,bh=hashlib.sha256(),hashlib.sha256();bad=[0,0,0];begin=time.monotonic()
    for first in range(0x3e000000,0x41800000,n):
        ref(first,n,*[x.ctypes.data for x in a]);cand(first,n,*[x.ctypes.data for x in b])
        for k in range(3):
            bad[k]+=int(np.count_nonzero(a[k]!=b[k]));ah.update(a[k].tobytes());bh.update(b[k].tobytes())
    out={'status':'PASS' if not any(bad) else 'FAIL','words_per_mapping':0x03800000,
         'mappings':['sigmoid(-z)','sigmoid(z)','tanh(z/2)'],'mismatches':bad,
         'source_sha256':sha(R/'shared_tail_corrected.c'),'dll_sha256':sha(T/'corrected.dll'),
         'reference_source_sha256':sha(pathlib.Path('E:/Download/entry.c')),
         'reference_output_sha256':ah.hexdigest(),'candidate_output_sha256':bh.hexdigest(),
         'seconds':time.monotonic()-begin,
         'limits':['local covered-domain replay, not frozen independent runner acceptance',
                   'no full-function official gate, target timing or all-target enumeration']}
    (R/'corrected-replay.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
if __name__=='__main__':main()
