"""Five exact natural rank streams, six C charts, independently seeded every 131072 words."""
from contextlib import contextmanager
import ctypes as ct
from fractions import Fraction as F
import gzip
import json
from math import factorial
import os
from pathlib import Path
import platform
import subprocess as sp
from tempfile import TemporaryDirectory
from time import monotonic

from synth import HERE,BASE,M,T,S,ARCH,FN,digest,sha,save,build,base

LINK=["-static-libgcc"]


def endpoint(x):
    # Positive Q160 series after 6 halvings, followed by 6 squarings.
    q=1<<160
    assert 0<x<4 and 2*q<16**41*factorial(41)
    term=a=q
    for i in range(1,41):
        term=term*x.numerator//(64*i*x.denominator)
        a+=term
    b=a+81
    for _ in range(6):
        a,b=a*a//q,-(-b*b//q)
    assert a>>81==b>>81
    return a>>81


def seed(w):
    delta=F(2)**((w>>23)-127)/M
    out=[]
    for s in (1,2):
        a=endpoint((M+w%M)*delta*s)
        b=endpoint(delta*s)-(1<<79)
        assert 0<b+1<1<<62 and a<1<<85
        out.extend([a>>64,a%(1<<64),b])
    return out


@contextmanager
def native(h):
    import _ctypes
    assert all(sha(h.KIT/n)==z for n,z in h.REF.items())
    src=(HERE/"core.c").read_bytes().replace(b"/* TABLE */",(HERE/"bank.inc").read_bytes())
    src+=b"\n"+(HERE/"check.c").read_bytes()
    with TemporaryDirectory(dir=HERE) as tmp:
        p=Path(tmp)
        lib=p/("fork.dll" if os.name=="nt" else "fork.so")
        sp.run(["gcc",*h.FLAGS,*LINK,"-include",str(h.KIT/"eik.h"),"-x","c","-",str(h.KIT/"template.c"),
                "-o",str(lib)],input=src,cwd=p,check=True,timeout=45,
               env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),tmp))
        dll=ct.CDLL(str(lib))
        try:
            u=ct.c_uint32
            for sym in ("probe","closed","check",*("eik_"+f for f in FN)):
                f=getattr(dll,sym)
                f.restype=u
                if sym=="check":
                    f.argtypes=[u,ct.POINTER(ct.c_uint64),ct.POINTER(u),ct.POINTER(u)]
                else:
                    f.argtypes=[u] if sym.startswith("eik_") else [u,u]
            yield dll,digest(src)
        finally:
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(dll._handle)


def run():
    tic=monotonic()
    b,c,d=build()
    assert d==json.loads((HERE/"design.json").read_bytes())
    assert digest(b)==sha("bank.bin") and digest(c)==sha("bank.inc")
    h=base().helper("fused-coordinate/test.py")
    dev,meta=h.dev()
    grid={(f,w) for f in range(3) for w in dev[ARCH[0],f]}
    calls=grid.copy()
    prior=HERE.parent/"octave-step/host.json"
    assert sha(prior)=="818175607f1aec552abbcdef1dfb4dd4a5db8ed70df25bab872a4963d651b535"
    old=json.loads(prior.read_bytes())["groups"]
    slope=[]
    records=[]
    with native(h) as (dll,tu):
        u=ct.c_uint32
        answers=(u*(10*T))()
        view=memoryview(answers).cast("B")
        for i in range(192):
            w=BASE+i*2*T
            origin=seed(w)
            stats=(u*6)()
            err=dll.check(w,(ct.c_uint64*6)(*origin),stats,answers)
            assert err==0 and stats[4]==stats[5],(hex(w),err)
            hashes=[]
            for g in range(5):
                assert (stats[g]>0)==(d["rows"][192*g+i]["kind"]=="live")
                hashes.append(digest(view[g*8*T:(g+1)*8*T]))
                if i>=128 and g<2:
                    assert old[i-128+320*g][-1]==hashes[-1]
                v=w+(g%2)*S
                f=g//2
                for j in (0,T,2*T-1):
                    assert getattr(dll,"eik_"+FN[f])(v+j)==answers[g*2*T+j]
                for sign in ((0,S) if f==2 else (0,)):
                    calls.update((f,v+sign+j) for j in (-1,0,1,T-1,T,T+1,2*T-1,2*T))
                    calls.update((f,v+sign+j) for j in range(0,2*T,6967))
            slope.append({"start":w,"h":list(stats),"hashes":hashes})
        for f,w in sorted(calls):
            y=getattr(dll,"eik_"+FN[f])(w)
            z=dll.probe(w,f)
            assert z in (0,y) and dll.closed(w,f)==y,(FN[f],hex(w),hex(z),hex(y))
            if (f,w) in grid:
                assert all(dev[a,f][w][0]==y for a in ARCH)
            records.append([f,w,(f,w) in grid,y,z])
    raw="".join(json.dumps(r,separators=(",",":"))+"\n" for r in records).encode()
    (HERE/"host.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    return {"pins":{n:sha(n) for n in ("core.c","check.c","host.py","design.json")},"tu":tu,
            "flags":[*h.FLAGS,*LINK],"refs":h.REF,"compiler":sp.check_output(["gcc","--version"]).decode().splitlines()[0],
            "platform":platform.platform(),"cpu":os.environ.get("PROCESSOR_IDENTIFIER","UNKNOWN"),
            "words":18*M,"hits":list(map(sum,zip(*(r["h"] for r in slope)))),"mismatch":0,
            "previous":sha(prior),"matched_groups":128,"history":meta["raw_sha256"],
            "exact_probes":len(records),"real_slow":sum(not r[4] for r in records),
            "trace":sha("host.jsonl.gz"),"plain":digest(raw),"columns":"f w dev exact probe",
            "seconds":round(monotonic()-tic,3),"by_layer":slope}


if __name__=="__main__":
    h=run()
    save("host.json",h)
    print(h["hits"],sum(h["hits"]),h["exact_probes"],h["real_slow"],h["seconds"])
