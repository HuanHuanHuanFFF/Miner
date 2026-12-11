"""Disjoint finite certificates for literal inverse-quadratic transition records."""

from collections import Counter
from contextlib import contextmanager
import ctypes as ct
from decimal import Decimal, localcontext
from fractions import Fraction as F
from hashlib import sha256
import gzip
import json
from math import ceil, gcd, lcm, prod
import os
from pathlib import Path
import struct
import subprocess as sp
from tempfile import TemporaryDirectory
from time import monotonic

import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
KIT=ROOT/".runtime/eik-r01"
PIN={"template.c":"3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df",
     "eik.h":"a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"}
LO,HI=0x3d000000,0x41800000
SIGN,NB=1<<31,1<<23
W=1<<16
MODES=("exp+","exp-","sigmoid+","sigmoid-","tanh")


def sha(v):
    return sha256(v).hexdigest()


def dump(v):
    return (json.dumps(v,indent=2)+"\n").encode("ascii")


def power(e):
    return F(1<<e) if e>=0 else F(1,1<<-e)


def val(w):
    return ((w&(NB-1))|NB)*power((w>>23)-150)


def exp2(v):
    e=v.numerator.bit_length()-v.denominator.bit_length()
    return e-int(v<power(e))


def rn(v):
    e=exp2(v)
    return ((e+126)<<23)+round(v*power(23-e))


def invq(p,mode):
    q=(p,1/p,p/(1-p),(1-p)/p,(1+p)/(1-p))[mode] if mode else p
    assert q>1
    return q


def switch(r,mode):
    p=(val(r)+val(r+1))/2
    q=invq(p,mode)
    with localcontext(prec=78):
        v=Decimal(q.numerator)/Decimal(q.denominator)
        lo,hi=F(v.next_minus().ln().next_minus()),F(v.next_plus().ln().next_plus())
    if mode==4:
        lo/=2
        hi/=2
    e=exp2(lo)
    assert e==exp2(hi),(r,mode)
    bias=(e+126)<<23
    unit=power(23-e)
    t=ceil(lo*unit)+bias
    assert t==ceil(hi*unit)+bias and LO<t<HI
    return t,e


def weights(rr):
    den=[prod(x-y for y in rr if x!=y) for x in rr]
    lc=lcm(*den)
    u=[lc//d for d in den]
    g=gcd(*u)
    v=[x//g for x in u]
    assert all(sum(c*x**m for c,x in zip(v,rr,strict=True))==0 for m in range(3))
    return v


def anti(r,mode):
    ds=[switch(x,mode)[0] for x in r]
    a=weights(r)
    s=sum(x*y for x,y in zip(a,ds,strict=True))
    w=sum(k for k in a if k>0)
    if abs(s)<=w:
        return None
    return ds,a,s,w


@contextmanager
def ref():
    for n,h in PIN.items():
        assert sha((KIT/n).read_bytes())==h
    cc=os.environ.get("CC","gcc")
    flags=["-std=c11","-O2","-ffreestanding","-fno-builtin","-ftrivial-auto-var-init=zero",
           "-fsanitize=undefined","-fsanitize-undefined-trap-on-error","-include",str(KIT/"eik.h")]
    with TemporaryDirectory(dir=ROOT/".runtime",prefix="inverse-transition-") as name:
        p=Path(name)
        out=p/("ref.dll" if os.name=="nt" else "ref.so")
        env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),name)
        sp.run([cc,*flags,"-shared",*(["-static-libgcc"] if os.name=="nt" else ["-fPIC"]),
                str(KIT/"template.c"),"-o",str(out)],check=True,cwd=name,env=env,timeout=50)
        dll=ct.CDLL(str(out))
        try:
            fns={}
            for f in MODES:
                fn=getattr(dll,"eik_"+f.rstrip("+-"))
                fn.argtypes=[ct.c_uint32]
                fn.restype=ct.c_uint32
                fns[f]=fn
            yield fns,sp.check_output([cc,"--version"],text=True).splitlines()[0],flags
        finally:
            import _ctypes
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(dll._handle)


def proposals(start,mode):
    seg=((0,1),(3,5),(11,13),(15,16))
    r=start+np.concatenate([np.arange(a*(W//16),b*(W//16),16,dtype=np.int64) for a,b in seg])
    ends=np.cumsum([0,*[(b-a)*(W//16)//16 for a,b in seg]])
    e=(r>>23)-127
    v=np.ldexp((r&(NB-1))+NB+0.5,e-23)
    if mode in (0,1):
        y=np.abs(np.log(v))
    elif mode in (2,3):
        y=np.abs(np.log(v)-np.log1p(-v))
    else:
        y=(np.log1p(v)-np.log1p(-v))*.5
    m,e=np.frexp(y)
    t=(e.astype(np.int64)+125)*NB+m*(2*NB)
    s=t-np.floor(t)
    assert np.isfinite(s).all()
    out=[]
    for a,b in zip(ends[:-1],ends[1:],strict=True):
        u=s[a:b]
        out.append([int(r[a+np.argmin(u)]),int(r[a+np.argmax(u)])])
    return [[v[(i+rev)%2] for i,v in enumerate(out)] for rev in (0,1)]


def find():
    t0=monotonic()
    positives=[]
    rows={}
    pairs=Counter()
    with ref() as (fns,gcc,flags):
        for im,mode in enumerate(MODES):
            sig=SIGN if mode.endswith("-") else 0
            down=bool(sig)
            ref_fn=fns[mode]
            b0,b1=sorted(ref_fn(x|sig) for x in (LO,HI-1))
            ct0,ct1,signs=0,0,Counter()
            r=(b0+W-1)//W*W
            for start in range(r,b1-W+1,W):
                assert start>>23==(start+W-1)>>23
                ct0+=1
                for proposal in proposals(start,im):
                    v=anti(proposal,im)
                    if v is None:
                        continue
                    ts,a,s,w=v
                    ends=[]
                    for j,z in zip(proposal,ts,strict=True):
                        before,after=ref_fn((z-1)|sig),ref_fn(z|sig)
                        assert before>j>=after if down else before<=j<after
                        ends.append([f"{before:08x}",f"{after:08x}"])
                        pairs[mode]+=2
                    ct1+=1
                    signs[str(int(s>0))]+=1
                    positives.append([mode,[f"{j:08x}" for j in proposal],
                                      [f"{j:08x}" for j in ts],a,s,w,ends])
                    break
            print(mode,ct0,ct1,flush=True)
            rows[mode]={"output_word_extremes":[f"{b0:08x}",f"{b1:08x}"],
                        "whole_tiles":ct0,"vetoed_tiles":ct1,"certificate_polarities":dict(signs)}
    val_bytes=b"".join((json.dumps(r,separators=(",",":"))+"\n").encode("ascii") for r in positives)
    zipped=gzip.compress(val_bytes,mtime=0)
    (HERE/"witnesses.jsonl.gz").write_bytes(zipped)
    d={"driver_sha256":sha(Path(__file__).read_bytes()),"freeze_sha256":sha((HERE/"SCREEN.md").read_bytes()),
       "rows":rows,"disjoint_certificates":len(positives),"adjacent_input_reference_calls":dict(pairs),
       "whole_finite_reference_calls":10+sum(pairs.values()),"raw_sha256":sha(val_bytes),"gzip_sha256":sha(zipped),
       "literal_piece_lower_bound":len(positives)+len(MODES),
       "reference_pins":PIN,"compiler":gcc,"flags":flags,"wall_seconds":round(monotonic()-t0,3)}
    (HERE/"screen.json").write_bytes(dump(d))
    print("certificates",len(positives),"raw reference calls",d["whole_finite_reference_calls"],flush=True)


if __name__=="__main__":
    find()
