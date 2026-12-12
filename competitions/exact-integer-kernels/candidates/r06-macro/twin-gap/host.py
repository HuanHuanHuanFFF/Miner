"""Independent intervals for 249 strata and exact-c tests of all three projections."""
import _ctypes
import ctypes as ct
from fractions import Fraction as F
import gzip
import json
from math import factorial
import os
from pathlib import Path
import subprocess as sp
from tempfile import TemporaryDirectory
from time import monotonic
from synth import HERE,BASE,M,S,T,N,FN,ARCH,helper,sha,digest,save,build

L=1<<17
LO=BASE&-L


def seed(w):
    def q79(z):
        z/=256
        U=1<<196
        assert 0<z<F(1,16) and 2*U<16**43*factorial(43)
        v=a=U
        for j in range(1,43):
            v=v*z.numerator//(j*z.denominator)
            a+=v
        b=a+85
        for _ in range(8):
            a,b=a*a//U,-(-b*b//U)
        lo,hi=[(U<<79)//v for v in (b,a)]
        assert 0<lo==hi<1<<79
        return lo
    dx=F(1,1<<(150-w//M))
    a=q79(dx*(M+w%M))
    delta=(1<<79)-1-q79(dx)
    assert 0<delta+1<1<<60
    return a>>64,a%(1<<64),delta


def run():
    tic=monotonic()
    helper0=helper("payload-base/synth.py").helper("fused-coordinate/test.py")
    dev,meta=helper0.dev()
    b,c,d=build()
    assert d==json.loads((HERE/"design.json").read_bytes())
    assert sha("bank.bin")==digest(b) and sha("bank.inc")==digest(c)
    assert all(sha(helper0.KIT/n)==v for n,v in helper0.REF.items())
    src=(HERE/"core.c").read_bytes().replace(b"/* TABLE */",c)+b"\n"+(HERE/"verify.c").read_bytes()
    grid={(f,w) for f in range(2) for w in dev[ARCH[0],f+1]}
    calls=grid.copy()
    rows=[]
    layers=[]
    flags=[*helper0.FLAGS,"-static-libgcc"]
    with TemporaryDirectory(dir=HERE) as tmp:
        lib=Path(tmp)/("test.dll" if os.name=="nt" else "test.so")
        sp.run(["gcc",*flags,"-include",str(helper0.KIT/"eik.h"),"-x","c","-",str(helper0.KIT/"template.c"),
                "-o",str(lib)],input=src,cwd=tmp,check=True,timeout=36,
               env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),tmp))
        dll=ct.CDLL(str(lib))
        try:
            u=ct.c_uint32
            p=ct.POINTER(u)
            for sym,args in (("check",[u,u,ct.c_uint64,ct.c_uint64,p,p]),("test",[u,u]),("closed",[u,u]),
                             ("eik_tanh",[u]),("eik_sigmoid",[u])):
                f=getattr(dll,sym)
                f.argtypes=args
                f.restype=u
            ans=(u*(2*L))()
            view=memoryview(ans).cast("B")
            for w in range(LO,BASE+N*2*T,L):
                joint=(u*5)()
                error=dll.check(w,*seed(w),ans,joint)
                assert error==0 and sum(joint)==L,(hex(w),error,list(joint))
                layers.append([w,*joint,digest(view[:4*L]),digest(view[4*L:])])
                for j in (0,T,L-1):
                    assert dll.eik_sigmoid(w+j)==ans[j] and dll.eik_tanh(w+j-M)==ans[L+j]
            assert len(layers)==249
            for i in range(N+1):
                w=BASE+i*2*T
                for f,off in ((0,0),(1,-M),(1,S-M)):
                    calls.update((f,w+off+j) for j in (-1,0,1,T-1,T,T+1,2*T-1))
                    calls.update((f,w+off+j) for j in range(0,2*T,6907))
            for f,w in sorted(calls):
                ref=getattr(dll,"eik_"+FN[f])(w)
                v=dll.test(w,f)
                assert (v<2 or v==ref) and dll.closed(w,f)==ref
                mag=M+w%S if f else w
                assert bool(v)==(BASE<=mag<BASE+N*2*T)
                if (f,w) in grid:
                    assert all(dev[a,f+1][w][0]==ref for a in ARCH)
                rows.append([f,w,(f,w) in grid,ref,v])
        finally:
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(dll._handle)
    raw="".join(json.dumps(r,separators=(",",":"))+"\n" for r in rows).encode()
    (HERE/"host.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    return {"driver":sha("host.py"),"pins":{n:sha(n) for n in ("design.json","core.c","verify.c")},
            "tu":digest(src),"flags":flags,"gcc":sp.check_output(["gcc","--version"]).decode().splitlines()[0],
            "refs":helper0.REF,"history":meta["raw_sha256"],"calls":len(rows),"closed":sum(r[4]<2 for r in rows),
            "trace":sha("host.jsonl.gz"),"plain":digest(raw),"columns":"f w dev ref probe",
            "order":"zWord outside both_reject sigma_only tanh_only both_hit hash_sigma hash_tanh",
            "function_words":3*len(layers)*L,"joint":list(map(sum,zip(*(r[1:6] for r in layers)))),
            "mismatch":0,"elapsed":round(monotonic()-tic,3),"layers":layers}


if __name__=="__main__":
    d=run()
    save("host.json",d)
    print(d["function_words"],d["joint"],d["calls"],d["closed"],d["elapsed"])
