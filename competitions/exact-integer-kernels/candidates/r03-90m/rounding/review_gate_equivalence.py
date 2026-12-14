"""Check that the split32 gate classifies exactly the certified ambiguity set."""
import ctypes,hashlib,json,pathlib,subprocess
import numpy as np
R=pathlib.Path(__file__).resolve().parent;T=R.parents[4]/'.runtime/eik-r03-rounding'
original=(R/'shared_tail_u32.c').read_text()
old='if (ambiguous) result=rounding_apply_exception32(w,kind,result);\n    return result;'
assert original.count(old)==1
instrumented=original.replace(old,'return ambiguous;')
driver='''
uint32_t review_u32_gates(uint32_t start,uint32_t n,uint32_t *words,uint8_t *kinds)
{
uint32_t count=0;
for(uint32_t i=0;i<n;++i) for(uint32_t k=0;k<3;++k) {
if(rounding_tail_u32(start+i,k)) {words[count]=start+i;kinds[count]=(uint8_t)k;++count;}
}
return count;
}
'''
source='#include <stdint.h>\n'+instrumented+driver
path=T/'gate-review.c';path.write_bytes(source.encode())
command=['gcc','-O2','-shared',str(path),'-o',str(T/'gate-review.dll')]
p=subprocess.run(command,capture_output=True)
(R/'gate-review-build.stdout.txt').write_bytes(p.stdout);(R/'gate-review-build.stderr.txt').write_bytes(p.stderr)
assert p.returncode==0,p.stderr
lib=ctypes.CDLL(str((T/'gate-review.dll').resolve()));f=lib.review_u32_gates
f.argtypes=[ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p,ctypes.c_void_p];f.restype=ctypes.c_uint32
n=1<<18;w=np.empty(3*n,dtype=np.uint32);k=np.empty(3*n,dtype=np.uint8);ws=[];ks=[]
for first in range(0x3e000000,0x41800000,n):
    count=int(f(first,n,w.ctypes.data,k.ctypes.data));ws.append(w[:count].copy());ks.append(k[:count].copy())
words=np.concatenate(ws);kinds=np.concatenate(ks)
reference=np.load(R/'all-ambiguities.npz')
ok=np.array_equal(words,reference['words']) and np.array_equal(kinds,reference['kinds'])
out={'status':'PASS' if ok else 'FAIL','words_per_mapping':0x03800000,'output_mappings':3,
     'reference_ambiguity_count':len(reference['words']),'u32_ambiguity_count':len(words),
     'exact_word_kind_sequence_equal':bool(ok),
     'source_sha256':hashlib.sha256((R/'shared_tail_u32.c').read_bytes()).hexdigest(),
     'instrumented_source_sha256':hashlib.sha256(source.encode()).hexdigest(),
     'instrumented_dll_sha256':hashlib.sha256((T/'gate-review.dll').read_bytes()).hexdigest(),
     'review_script_sha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
     'limits':['same-host gate equivalence; candidate is unchanged','not target timing or official acceptance']}
(R/'gate-equivalence-review.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
assert ok
