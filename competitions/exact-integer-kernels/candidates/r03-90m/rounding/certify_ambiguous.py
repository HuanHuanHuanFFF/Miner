"""Collect every ambiguity, then independently certify it with integer intervals."""
import ctypes,hashlib,json,pathlib,time
import numpy as np
from build_certified_tail import I,ONE,S,BITS,exact_word
R=pathlib.Path(__file__).resolve().parent
TMP=R.parents[4]/'.runtime'/'eik-r03-rounding'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def round_point(n):
    k=n.bit_length()-1;shift=k-23
    m=n>>shift;rem=n- (m<<shift);half=1<<(shift-1)
    m+=rem>half or (rem==half and (m&1))
    return ((k-BITS+127)<<23)+(m-0x800000)
def main():
    lib=ctypes.CDLL(str((TMP/'corrected.dll').resolve()))
    f=lib.ambiguity_bulk
    f.argtypes=[ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p]
    f.restype=ctypes.c_uint32
    maxn=1<<18
    w=np.empty(maxn*3,dtype=np.uint32);o=np.empty(maxn*3,dtype=np.uint32);k=np.empty(maxn*3,dtype=np.uint8)
    words=[];outputs=[];kinds=[];begin=time.monotonic()
    for first in range(0x3e000000,0x41800000,maxn):
        n=int(f(first,maxn,w.ctypes.data,o.ctypes.data,k.ctypes.data))
        words.append(w[:n].copy());outputs.append(o[:n].copy());kinds.append(k[:n].copy())
    words=np.concatenate(words);outputs=np.concatenate(outputs);kinds=np.concatenate(kinds)
    np.savez_compressed(R/'all-ambiguities.npz',words=words,outputs=outputs,kinds=kinds)
    print('collected',len(words),'ambiguous output cases in',time.monotonic()-begin,'seconds',flush=True)
    cache_word=-1;pi=None;expected=[];bounds_hash=hashlib.sha256();errors=[]
    for i,(wi,oi,ki) in enumerate(zip(words,outputs,kinds)):
        word,kind=int(wi),int(ki)
        if cache_word!=word:
            pi=ONE/(ONE+exact_word(word).exp_positive());cache_word=word
        value=pi if kind==0 else ONE-pi.scale(kind)
        a,b=round_point(value.lo),round_point(value.hi)
        assert a==b,('insufficient interval precision',word,kind,a,b)
        bounds_hash.update((str(value.lo)+','+str(value.hi)+'\n').encode())
        expected.append(a)
        if a!=int(oi):errors.append((word,kind,a-int(oi)))
        if i and i%10000==0:print('certified',i,'elapsed',time.monotonic()-begin,flush=True)
    expected=np.array(expected,dtype=np.uint32)
    np.savez_compressed(R/'certified-ambiguities.npz',words=words,outputs=outputs,kinds=kinds,expected=expected)
    ex=np.load(R/'integer-exceptions.npz')
    reference={(int(w),kind): 1 if ((int(m)>>(2*kind))&3)==1 else -1
               for w,m in zip(ex['words'],ex['masks']) for kind in range(3) if ((int(m)>>(2*kind))&3)}
    found={(w,k):d for w,k,d in errors}
    assert found==reference,('exception-set-mismatch',len(found),len(reference))
    out={'all_covered_words_per_mapping':0x03800000,'output_mappings':3,'ambiguous_output_cases':len(words),
         'mathematically_confirmed_corrections':len(errors),'all_parent_derived_exceptions_confirmed':True,
         'all_other_ambiguous_outputs_confirmed':True,'interval_fractional_bits':BITS,
         'interval_bound_stream_sha256':bounds_hash.hexdigest(),'seconds':time.monotonic()-begin,
         'fragment_source_sha256':sha(R/'shared_tail_corrected.c'),'collector_dll_sha256':sha(TMP/'corrected.dll'),
         'certifier_sha256':sha(pathlib.Path(__file__)),'interval_generator_sha256':sha(R/'build_certified_tail.py'),
         'ambiguities_sha256':sha(R/'all-ambiguities.npz'),'certified_ambiguities_sha256':sha(R/'certified-ambiguities.npz'),
         'limits':['certificate covers the stated interval and mathematical generator assumptions',
                   'C exhaustive ambiguity enumeration must be trusted/replayed or formally verified',
                   'no full-domain official gate, sanitizer, per-target proof, or timing claim']}
    (R/'ambiguity-certificate.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
if __name__=='__main__':main()
