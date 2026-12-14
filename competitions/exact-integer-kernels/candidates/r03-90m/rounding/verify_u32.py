"""Whole covered-domain equivalence check for the 32-bit-only variant."""
import hashlib,json,pathlib,time
import numpy as np
from verify_corrected import get
R=pathlib.Path(__file__).resolve().parent
T=R.parents[4]/'.runtime'/'eik-r03-rounding'
ref=get(T/'corrected.dll','corrected_bulk');cand=get(T/'u32.dll','u32_bulk')
n=1<<19;a=[np.empty(n,dtype=np.uint32) for _ in range(3)];b=[np.empty(n,dtype=np.uint32) for _ in range(3)]
ah,bh=hashlib.sha256(),hashlib.sha256();bad=[0,0,0];first_bad=[[],[],[]];begin=time.monotonic()
for first in range(0x3e000000,0x41800000,n):
    ref(first,n,*[x.ctypes.data for x in a]);cand(first,n,*[x.ctypes.data for x in b])
    for k in range(3):
        mismatch=np.flatnonzero(a[k]!=b[k]);bad[k]+=len(mismatch)
        for j in mismatch[:max(0,16-len(first_bad[k]))]:first_bad[k].append({'z_word':hex(first+int(j)),'expected':hex(int(a[k][j])),'actual':hex(int(b[k][j]))})
        ah.update(a[k].tobytes());bh.update(b[k].tobytes())
out={'status':'PASS' if not any(bad) else 'FAIL','words_per_mapping':0x03800000,'mismatches':bad,
     'source_sha256':hashlib.sha256((R/'shared_tail_u32.c').read_bytes()).hexdigest(),
     'dll_sha256':hashlib.sha256((T/'u32.dll').read_bytes()).hexdigest(),
     'reference_source_sha256':hashlib.sha256((R/'shared_tail_corrected.c').read_bytes()).hexdigest(),
     'reference_output_sha256':ah.hexdigest(),'candidate_output_sha256':bh.hexdigest(),
     'seconds':time.monotonic()-begin,'first_mismatches':first_bad,
     'limits':['covered-domain arithmetic equivalence only','no target benchmark, official gate, or all-function completeness']}
(R/'u32-replay.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
