"""External interval oracle for both frozen C kernels, without rewriting receipts."""
import _ctypes
import ctypes as ct
from fractions import Fraction as F
from hashlib import sha256
import json
from math import factorial
import os
from pathlib import Path
import subprocess as sp
from tempfile import TemporaryDirectory
from time import monotonic

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
L,M,S,Q=131072,1<<23,1<<31,1<<79
PINS={"telescoping-activation/SHA256SUMS":"bbc33538e9e990465d8a8ecc02f0e25110582845f59b8146dcadcbbd44ab8109",
      "carry-span/SHA256SUMS":"deceaa9d0f516a2b0aff79002ea50e241b78b3742c2be632283b43ef1e97c0b2",
      "octave-step/host.json":"818175607f1aec552abbcdef1dfb4dd4a5db8ed70df25bab872a4963d651b535",
      "hybrid-axis/host.json":"5d98d25f6a99fdd6027f4bc477bc85a1dcbab39d37fad03ba61b214493b65fd1",
      "octave-step/check.c":"2e1da64b71b1e356a91d73e9abd8e4d59e0cee588e28fce599eecb14492df552"}


def digest(b):
    return sha256(b).hexdigest()


def sha(p):
    return digest((HERE/p).read_bytes())


def load(p):
    return json.loads((ROOT/p).read_bytes())


def save(p,d):
    (HERE/p).write_bytes((json.dumps(d,indent=2)+"\n").encode())


def pins():
    for n,z in PINS.items():
        p=ROOT/n
        assert sha(p)==z
        if p.name=="SHA256SUMS":
            for line in p.read_text().splitlines():
                v,key=line.split(maxsplit=1)
                assert sha(p.parent/key)==v


def box(x):
    u=1<<185
    # exp(x/128), positive terms, geometric tail < one unit at Q185.
    t=abs(x)/128
    assert 0<t<F(1,16) and 2*u<16**42*factorial(42)
    a=c=u
    for i in range(1,42):
        c=c*t.numerator//(t.denominator*i)
        a+=c
    b=a+83
    for _ in range(7):
        a,b=a*a//u,-(-b*b//u)
    return (F(u,b),F(u,a)) if x<0 else (F(a,u),F(b,u))


def seed(w,tan):
    step=F(2)**((w>>23&255)-127)/M*(2 if tan else -1)
    a,b=box(step*(M+w%M))
    delta=box(step)
    e=next(j for j in range(-12,1) if F(2)**j<=a<F(2)**(j+1))
    assert b<F(2)**(e+1)
    v,u=[int(t*Q/F(2)**e) for t in (a,b)]
    p,q=[int(abs(t-1)*Q) for t in delta]
    assert v==u and p==q and 0<p+1<1<<60 and (not tan or e==0)
    return [e,v>>64,v%(1<<64),p]


def run():
    tic=monotonic()
    pins()
    tan=load("telescoping-activation/host.json")
    exp=load("carry-span/measure.json")
    prior1={r[0]:r[-1] for r in load("hybrid-axis/host.json")["groups"]}
    prior2={int(r[0],16):r[-1] for r in load("octave-step/host.json")["groups"]}
    oracle=ROOT/"octave-step/check.c"
    kit=HERE.parents[4]/".runtime/eik-r01"
    assert exp["exact_c"]==tan["kit"] and all(sha(kit/n)==v for n,v in tan["kit"].items())
    sep=b"\n"
    body=(ROOT/"telescoping-activation/generated.c").read_bytes().split(b"uint32_t closed(")[0]
    body=body.replace(b"bank",b"tan_table")+sep+(ROOT/"carry-span/generated.c").read_bytes().split(b"uint32_t sweep(")[0]
    body+=sep+b"#define octave(w) (span((w),0)>1u?span((w),0):0u)\n"
    body+=oracle.read_bytes().split(b"uint32_t probe(")[0]+sep+(HERE/"verify.c").read_bytes()
    out={"tanh":[],"exp":[]}
    linked=[0,0]
    probes=0
    flags=[*tan["flags"],"-static-libgcc"]
    with TemporaryDirectory(dir=HERE) as tmp:
        lib=Path(tmp)/("span.dll" if os.name=="nt" else "span.so")
        sp.run(["gcc",*flags,"-include",str(kit/"eik.h"),str(kit/"template.c"),"-x","c","-","-o",str(lib)],
               input=body,check=True,timeout=38,cwd=tmp,env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),tmp))
        dll=ct.CDLL(str(lib))
        try:
            U=ct.c_uint32
            P=ct.POINTER(U)
            W=ct.c_uint64
            for n,args in (("check_tan",[U,U,W,W,P,P]),("group",[U,ct.c_int32,U,W,W,P,P]),
                           ("compare_exp",[U,P,P]),("eik_exp",[U]),("eik_tanh",[U])):
                fn=getattr(dll,n)
                fn.restype=U
                fn.argtypes=args
            values=(U*L)()
            for i in range(257):
                w=0x3bfe0000+i*L
                st=(U*3)()
                v=dll.check_tan(w,*seed(w,True)[1:],st,values)
                assert not v and list(st)==tan["strata"][i],(hex(w),v,list(st))
                out["tanh"].append([w,*st,digest(bytes(values))])
                for j in (0,32767,32768,65535,65536,98303,98304,L-1):
                    assert values[j]==dll.eik_tanh(w+j)==dll.eik_tanh(w+j+S)-S
                    probes+=2
            for i in range(256):
                w=0xbf000000+i*L
                st,both=(U*3)(),(U*3)()
                err=dll.group(w,*seed(w,False),values,st)
                assert not err and dll.compare_exp(w,values,both)==0,(hex(w),err)
                assert st[1]==both[2]==exp["hits"][i] and sum(both)==L
                assert both[0]==8192*sum(w<=r[1]<w+L for r in exp["seams"])
                fp=digest(bytes(values))
                for j,p in enumerate((prior1,prior2)):
                    if w in p:
                        assert fp==p[w]
                        linked[j]+=1
                for j in (0,L//2,L-1):
                    assert values[j]==dll.eik_exp(w+j)
                    probes+=1
                out["exp"].append([w,*both,fp])
        finally:
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(dll._handle)
    assert linked==[192,192]
    return {"script":sha("full.py"),"core":sha("verify.c"),"plan":sha("PLAN.md"),"pins":PINS,
            "tu":digest(body),"flags":flags,"refs":tan["kit"],"compiler":sp.check_output(["gcc","--version"]).decode().splitlines()[0],
            "exact_calls":probes,"matches":linked,"order":"start [tanh outer or exp seam] reject accept positive/magnitude truth hash",
            "census":[514*L,256*L],"per_sign":{k:list(map(sum,zip(*(r[1:4] for r in rows)))) for k,rows in out.items()},
            "wrong":0,"elapsed":round(monotonic()-tic,3),"rows":out}


if __name__=="__main__":
    d=run()
    save("full.json",d)
    print(d["per_sign"],d["exact_calls"],d["matches"],d["elapsed"])
