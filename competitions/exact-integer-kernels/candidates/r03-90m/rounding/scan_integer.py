"""Exhaust all 58,720,256 covered words against accepted public parent #50.

This is discovery material, separate from any future frozen confirmation.
It does not stand in for official all-2^32-input checks on all targets.
"""
import ctypes,hashlib,json,pathlib,time
import numpy as np
R=pathlib.Path(__file__).resolve().parent
TMP=R.parents[4]/'.runtime'/'eik-r03-rounding'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def bulk(path,name):
    lib=ctypes.CDLL(str(path.resolve()))
    f=getattr(lib,name)
    f.argtypes=[ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p]
    f.restype=None
    return f
def main():
    ref=bulk(TMP/'parent-r.dll','oracle_bulk')
    cand=bulk(TMP/'fragment.dll','fragment_bulk')
    start,stop=0x3e000000,0x41800000
    nmax=1<<19
    a=[np.zeros(nmax,dtype=np.uint32) for _ in range(3)]
    b=[np.zeros(nmax,dtype=np.uint32) for _ in range(3)]
    totals=[0,0,0];maxdiff=[0,0,0];samples=[[],[],[]]
    keys=[];codes=[];begin=time.monotonic()
    ah=hashlib.sha256();bh=hashlib.sha256()
    for first in range(start,stop,nmax):
        n=min(nmax,stop-first)
        ref(first,n,*[x.ctypes.data for x in a]);cand(first,n,*[x.ctypes.data for x in b])
        code=np.zeros(n,dtype=np.uint8)
        for kind in range(3):
            ah.update(a[kind][:n].tobytes());bh.update(b[kind][:n].tobytes())
            delta=a[kind][:n].astype(np.int64)-b[kind][:n].astype(np.int64)
            maxdiff[kind]=max(maxdiff[kind],int(np.abs(delta).max()))
            bad=np.flatnonzero(delta)
            totals[kind]+=len(bad)
            code[delta==1]|=np.uint8(1<<(2*kind))
            code[delta==-1]|=np.uint8(2<<(2*kind))
            assert not np.any(np.abs(delta)>1),(first,kind,maxdiff[kind])
            for j in bad[:max(0,32-len(samples[kind]))]:
                samples[kind].append({'z_word':hex(first+int(j)), 'expected_word':hex(int(a[kind][j])), 'actual_word':hex(int(b[kind][j]))})
        bad=np.flatnonzero(code)
        keys.append((first+bad).astype(np.uint32));codes.append(code[bad])
    words=np.concatenate(keys);masks=np.concatenate(codes)
    np.savez_compressed(R/'integer-exceptions.npz',words=words,masks=masks)
    out={'kind':'whole covered-domain public-parent differential discovery',
         'domain_z_words':[hex(start),hex(stop)],'words_per_mapping':stop-start,
         'mappings':['sigmoid(-z)','sigmoid(z)','tanh(z/2)'],
         'disagreements':totals,'max_word_difference':maxdiff,'exceptions_union':len(words),
         'seconds':time.monotonic()-begin,'source_sha256':sha(R/'shared_tail_quartic.c'),
         'generator_sha256':sha(R/'build_certified_tail.py'),'scanner_sha256':sha(pathlib.Path(__file__)),
         'reference_source_sha256':sha(pathlib.Path('E:/Download/entry.c')),
         'reference_dll_sha256':sha(TMP/'parent-r.dll'),'fragment_dll_sha256':sha(TMP/'fragment.dll'),
         'reference_output_sha256':ah.hexdigest(),'candidate_output_sha256':bh.hexdigest(),
         'exceptions_sha256':sha(R/'integer-exceptions.npz'),'first_disagreements':samples,
         'limits':['public parent is a differential oracle, not the official reference proof',
                   'coverage is only z in [0.125,16), not all functions/all words',
                   'no official gate, target instructions or UBSan/ASan check']}
    (R/'integer-scan.json').write_text(json.dumps(out,indent=2))
    print(json.dumps({k:v for k,v in out.items() if k!='first_disagreements'},indent=2))
if __name__=='__main__':main()
