"""Discover a possible large-tail equivalence; no integration or proof implied."""
import ctypes,hashlib,json,pathlib,time
import numpy as np
R=pathlib.Path(__file__).resolve().parent;T=R.parents[4]/'.runtime/eik-r03-rounding'
lib=ctypes.CDLL(str((T/'tail-identity.dll').resolve()));f=lib.tail_identity_scan
f.argtypes=[ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_uint32];f.restype=ctypes.c_uint32
w=np.empty(64,dtype=np.uint32);s=w.copy();e=w.copy()
def word(x):return int(np.float32(x).view(np.uint32))
out={'status':'full-tail numerical discovery against public #50, not mathematical proof',
     'reference_source_sha256':hashlib.sha256(pathlib.Path('E:/Download/entry.c').read_bytes()).hexdigest(),
     'ranges':[]}
for a,b in [(16.,24.),(24.,28.),(28.,32.),(32.,64.),(64.,104.)]:
    begin=time.monotonic();n=int(f(word(a),word(b),w.ctypes.data,s.ctypes.data,e.ctypes.data,64))
    row={'abs_input':[a,b],'words':word(b)-word(a),'disagreements':n,'seconds':time.monotonic()-begin,
         'first_disagreements':[{'input_word':hex(int(w[i])),'sigmoid_word':hex(int(s[i])),'exp_word':hex(int(e[i]))} for i in range(min(n,64))]}
    out['ranges'].append(row);print({k:v for k,v in row.items() if k!='first_disagreements'},flush=True)
(R/'tail-identity-results.json').write_text(json.dumps(out,indent=2))
