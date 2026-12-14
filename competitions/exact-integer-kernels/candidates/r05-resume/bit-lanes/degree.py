"""All-input Boolean output-lane degrees, jointly over the 32 output bits.

A shift/XOR/mask circuit whose data path has at most d layers of AND/OR
has Boolean degree at most 2**d (fixed shifts, no data-dependent table
or carry). This test looks for exact varying lanes worth constructing
without reading them back from a table. It says nothing about integer
addition or MUL, which can generate large degree in one instruction.
"""

import argparse
import ctypes as ct
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
PARENT=HERE.parents[1]/"r03-90m/analysis/public-champion-50.c"
HEADER=ROOT/".runtime/eik-r01/eik.h"
PARENT_SHA="88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
HEADER_SHA="a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
TESTS=(("exp",0,0),("exp",1,0),("sigmoid",0,0),("sigmoid",1,0),("tanh",0,-1))
FUNCS=("exp","sigmoid","tanh")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def digest_array(a):
    return hashlib.sha256(memoryview(a.astype(a.dtype.newbyteorder("<"),copy=False)).cast("B")).hexdigest()


def transform(a):
    n=len(a)
    assert n>0 and n&(n-1)==0
    for bit in range(n.bit_length()-1):
        k=1<<bit
        a=a.reshape(-1,k*2)
        np.bitwise_xor(a[:,k:],a[:,:k],out=a[:,k:])
        a=a.reshape(n)


def mask_degrees(n):
    # Popcount of each monomial mask, much narrower than uint32.
    cnt=np.zeros(n,dtype=np.uint8)
    for k in range(n.bit_length()-1):
        cnt[1<<k:2<<k]=cnt[:1<<k]+1
    return cnt


def audit(g,fn,sign,e):
    n=1<<23
    start=(sign<<31)|((e+127)<<23)
    words=np.arange(n,dtype=np.uint32)
    words |= np.uint32(start)
    y=np.empty_like(words)
    g.batch(FUNCS.index(fn),words.ctypes.data,y.ctypes.data,n)
    del words
    truth=digest_array(y)
    varying=np.bitwise_or.reduce(y)^np.bitwise_and.reduce(y)
    transform(y)
    anf=digest_array(y)
    pop=mask_degrees(n)
    # `bitwise_or.at` combines all coefficients of the same degree into
    # one 32-bit lane mask without a probability or floating-point model.
    terms=np.zeros(24,dtype=np.uint32)
    np.bitwise_or.at(terms,pop,y)
    degrees=[max((d for d,t in enumerate(terms) if int(t)&(1<<b)),default=-1)
             for b in range(32)]
    assert sum(1<<i for i,d in enumerate(degrees) if d>=1)==int(varying)
    # Möbius transform is its own inverse over GF(2). Bind it to the full
    # original outputs, not merely to a second independent sample.
    transform(y)
    assert digest_array(y)==truth
    dynamic=[d for d in degrees if d>=1]
    record=dict(function=fn,negative=bool(sign),input_exp=e,words=n,
                truth_sha256_le=truth,anf_sha256_le=anf,
                varying_bits=len(dynamic),min_varying_degree=min(dynamic),
                max_varying_degree=max(dynamic),degrees_low_to_high=degrees)
    print(fn,sign,e,len(dynamic),min(dynamic),max(dynamic),flush=True)
    return record


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    assert sha(HEADER)==HEADER_SHA and sha(PARENT)==PARENT_SHA
    toy=np.array([0,1,1,0,0,1,1,1],dtype=np.uint32)
    transform(toy)
    assert toy.tolist()==[0,1,1,0,0,0,0,1]
    with tempfile.TemporaryDirectory(prefix="eik-r05-bit-lanes-",dir=ROOT/".runtime") as work:
        f=Path(work)/("test.dll" if os.name=="nt" else "test.so")
        cc=os.environ.get("CC","gcc")
        subprocess.run([cc,"-shared","-O2","-std=c11","-DEIK_SEL=0","-include",str(HEADER),
            str(PARENT),str(HERE.parent/"shift-screen/batch.c"),"-o",str(f)],check=True)
        g=ct.CDLL(str(f))
        g.batch.argtypes=[ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_uint32]
        g.batch.restype=None
        try:
            rows=[audit(g,*s) for s in TESTS]
        finally:
            if os.name=="nt":
                import _ctypes
                _ctypes.FreeLibrary(g._handle)
    report=dict(scope="natural binades, no official seeds, only Boolean lane complexity and no score",
                parent_sha256=PARENT_SHA,header_sha256=HEADER_SHA,seed=None,rows=rows)
    a.out.write_text(json.dumps(report,indent=2)+"\n",encoding="ascii",newline="\n")


if __name__=="__main__":
    main()
