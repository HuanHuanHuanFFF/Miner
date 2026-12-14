"""Exact per-binade oracle for one table value and one ALU post-operation.

The index is completely free, including non-contiguous/hash assignments.
For a chosen single result map, each word determines the needed 32-bit
table constant. The best K entries are simply the K heaviest classes.
No output from this tool is an admissible kernel or an official score.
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
CAPS=(4096,8192,16384)
UP=1<<23
TESTS=(("exp",1,0),("exp",0,0),("sigmoid",0,0),("sigmoid",1,0),("tanh",0,-1))
OP_NAMES=("exp","sigmoid","tanh")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def exact_top_counts(keys,caps=CAPS):
    # Keys are the *necessary and sufficient* row value, not the candidate
    # index. Sort the entire unsigned lane, then count each run exactly.
    vals=keys.copy()
    vals.sort()
    runs=np.r_[0, 1+np.flatnonzero(vals[:-1]!=vals[1:]),len(vals)]
    counts=np.diff(runs)
    counts.sort()
    return dict(distinct=len(counts), covered={k:int(counts[-k:].sum()) for k in caps})


def inverse_odd(w):
    # Newton doubles known low bits of the inverse at every step. uint32
    # wrap is intended; inverse starts valid modulo two for all odd w.
    assert (w&1).all()
    x=np.ones_like(w)
    for _ in range(5):
        x*=np.uint32(2)-w*x
    assert (w*x==1).all()
    return x


def variants(word, residual, target):
    # We freely grant the orientation and output-binade base. This makes
    # the model stronger than just applying the ALU op to the ABI word.
    yield "lookup-only",target
    for q in (0,1,2,3,4):
        u=residual>>q
        yield f"add-shr{q}",target-u
        yield f"xor-shr{q}",target^u
    for q in (1,2):
        u=residual<<q
        yield f"add-shl{q}",target-u
        yield f"xor-shl{q}",target^u
    # This asks for an *exact modular product*, not multiply-high followed
    # by an extra extraction. For an odd multiplicand there is one key.
    for name,u in (("raw",word),("center",residual),("odd-phase",residual<<1)):
        odd=u|np.uint32(1)
        yield "mul-odd-"+name,target*inverse_odd(odd)


def test(lib,fn,sign,e,bits):
    n=1<<bits
    span=UP//n
    u=np.arange(n,dtype=np.uint32)
    x=u*np.uint32(span)+((u*np.uint32(0xdad26b)+np.uint32(0xa63f1))&np.uint32(span-1))
    w=x|np.uint32((sign<<31)|((e+127)<<23))
    y=np.empty_like(w)
    lib.batch(OP_NAMES.index(fn),w.ctypes.data,y.ctypes.data,n)
    increasing=not(sign and fn!="tanh")
    assert ((y[1:]>=y[:-1]) if increasing else (y[1:]<=y[:-1])).all()
    # Giving the lower output word for free avoids a bit-field mismatch
    # being counted as an obstruction.
    y=(y-y[0]) if increasing else (y[0]-y)
    rows=[]
    for name,a in variants(w,x,y):
        rows.append(dict(shape=name,**exact_top_counts(a)))
    best={k:max(rows,key=lambda r:r["covered"][k])["shape"] for k in CAPS}
    best_n={k:max(r["covered"][k] for r in rows) for k in CAPS}
    print(fn,sign,e,n,{k:(best[k],best_n[k],round(best_n[k]/n,6)) for k in CAPS},flush=True)
    return dict(function=fn,negative=bool(sign),input_exp=e,n=n,variants=rows,best=best,best_n=best_n)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    p.add_argument("--bits",type=int,choices=range(17,24),default=23)
    a=p.parse_args()
    assert sha(HEADER)==HEADER_SHA and sha(PARENT)==PARENT_SHA
    # Verify histogram and inverse primitives on small explicit examples.
    assert exact_top_counts(np.array([1,1,2,2,2,99],dtype=np.uint32),(1,2))["covered"]=={1:3,2:5}
    assert [int(v) for v in inverse_odd(np.array([1,3,0xffffffff],dtype=np.uint32))]==[1,2863311531,4294967295]
    cc=os.environ.get("CC","gcc")
    wrapper=HERE.parent/"shift-screen/batch.c"
    with tempfile.TemporaryDirectory(prefix="eik-r05-free-lookup-",dir=ROOT/".runtime") as td:
        path=Path(td)/("ref.dll" if os.name=="nt" else "ref.so")
        subprocess.run([cc,"-O2","-std=c11","-shared","-DEIK_SEL=0","-include",str(HEADER),
                        str(PARENT),str(wrapper),"-o",str(path)],check=True)
        g=ct.CDLL(str(path))
        g.batch.argtypes=[ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_uint32]
        g.batch.restype=None
        try:
            rows=[test(g,*s,a.bits) for s in TESTS]
        finally:
            if os.name=="nt":
                import _ctypes
                _ctypes.FreeLibrary(g._handle)
    result={"scope":"one post-load ALU expression with arbitrary free table index/membership, sign and rank origin; not a lower bound on all C",
            "reference_sha256":PARENT_SHA,"header_sha256":HEADER_SHA,
            "whole_binade":a.bits==23,"words_per_mapping":1<<a.bits,
            "oracle_table_cap_entries":CAPS,"seed":None,"data":rows}
    data=json.dumps(result,indent=2)+"\n"
    a.output.write_text(data,encoding="ascii",newline="\n")


if __name__=="__main__":
    main()
