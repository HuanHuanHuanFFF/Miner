"""Exhaust the ten binades; custom Q79 bound plus independent exact-c probes."""
from contextlib import contextmanager
import ctypes as ct
from fractions import Fraction as F
import gzip
import json
import os
from pathlib import Path
import platform
import subprocess as sp
from tempfile import TemporaryDirectory
from time import monotonic

from synth import HERE,M,S,D,LO,ARCH,digest,sha,parent,save,build,unique

R=1<<79
L=1<<17


def fx(x):
    # Q192 positive recurrence, z=x/256 < 1/8.
    Q=1<<192
    z=abs(x)/256
    assert 0<z<F(1,8)
    term=low=Q
    for j in range(1,46):
        term=term*z.numerator//(z.denominator*j)
        low+=term
    # Each term loses <2 units; tail <=2*(1/8)^46.
    from math import factorial
    assert 2*Q < 8**46*factorial(46)
    high=low+91
    for _ in range(8):
        low,high=low*low//Q,-(-high*high//Q)
    if x<0:
        return [F(Q,v) for v in (high,low)]
    return [F(v,Q) for v in (low,high)]


def start(w):
    s=w>>31
    e=(w>>23&255)-127
    inc=F((1-2*s)<<e,M)
    v=fx((M+w%M)*inc)
    k=unique((t.numerator.bit_length()-t.denominator.bit_length()) for t in v)
    E=k-int(v[0]<F(2)**k)
    assert F(2)**E<v[0]<v[1]<F(2)**(E+1)
    a=unique(int(t*R/F(2)**E) for t in v)
    b=unique(int(abs(t-1)*R) for t in fx(inc))
    assert R<=a<2*R and 0<b+1<1<<61
    return E,a>>64,a%(1<<64),b


@contextmanager
def native(h):
    import _ctypes
    assert all(sha(h.KIT/n)==v for n,v in h.REF.items())
    b=(HERE/"core.c").read_bytes().replace(b"/* TABLE */",(HERE/"bank.inc").read_bytes())
    b+=b"\n"+(HERE/"check.c").read_bytes()
    with TemporaryDirectory(dir=HERE) as tmp:
        p=Path(tmp)
        lib=p/("exp.dll" if os.name=="nt" else "exp.so")
        sp.run(["gcc",*h.FLAGS,"-include",str(h.KIT/"eik.h"),"-x","c","-",str(h.KIT/"template.c"),
                "-o",str(lib)],input=b,cwd=p,check=True,timeout=38,
               env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),tmp))
        dll=ct.CDLL(str(lib))
        try:
            u=ct.c_uint32
            for sym in ("probe","closed","eik_exp","group"):
                f=getattr(dll,sym)
                f.restype=u
                f.argtypes=[u] if sym!="group" else [u,ct.c_int32,u,ct.c_uint64,ct.c_uint64,ct.POINTER(u),ct.POINTER(u)]
            yield dll,digest(b)
        finally:
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(dll._handle)


def run():
    tic=monotonic()
    h=parent().helper("fused-coordinate/test.py")
    hist,meta=h.dev()
    binary,source,d=build()
    assert d==json.loads((HERE/"design.json").read_bytes()) and d["live"]==90
    assert binary==(HERE/"bank.bin").read_bytes() and source==(HERE/"bank.inc").read_bytes()
    grid=set(hist[ARCH[0],0])
    words=grid.copy()
    cuts=set()
    for k,a,b in d["limits"]["blocks"]:
        cuts.update((k*D+a,k*D+b+1,k*D))
        cuts.update(k*D+(j<<16) for j in range(-45,46) if a<=j<<16<=b)
    for x in cuts:
        if M<=x<32*M:
            e=x.bit_length()-24
            w=LO+e*M+((x>>e)-M)
            words.update(w+s*S+j for s in range(2) for j in (-2,-1,0,1,2))
    records=[]
    groups=[]
    with native(h) as (lib,tu):
        values=(ct.c_uint32*L)()
        for s in range(2):
            for i in range(320):
                w=LO+s*S+i*L
                st=(ct.c_uint32*3)()
                args=start(w)
                err=lib.group(w,*args,values,st)
                assert not err and st[0]+st[1]==L,(hex(w),err,*st)
                groups.append([f"{w:08x}",st[0],st[1],st[2],digest(bytes(values))])
                for j in (0,L//2,L-1):
                    assert values[j]==lib.eik_exp(w+j)
                    words.add(w+j)
                for j in (-1,0,1):
                    words.add(w+j)
                    words.add(w+L+j)
        for w in sorted(words):
            ref=lib.eik_exp(w)
            p=lib.probe(w)
            assert p in (0,ref) and lib.closed(w)==ref
            if not LO<=w%S<LO+5*M:
                assert p==0
            if w in grid:
                assert all(hist[a,0][w][0]==ref for a in ARCH)
            records.append([w,w in grid,ref,p])
    raw="".join(json.dumps(r,separators=(",",":"))+"\n" for r in records).encode()
    (HERE/"host.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    summary=[sum(t[2] for t in groups[i:i+64]) for i in range(0,len(groups),64)]
    return {"files":{n:sha(n) for n in ("core.c","check.c","check.py","design.json")},"tu":tu,"kit":h.REF,
            "flags":h.FLAGS,"gcc":sp.check_output(["gcc","--version"]).decode().splitlines()[0],
            "platform":platform.platform(),"cpu":os.environ.get("PROCESSOR_IDENTIFIER","UNKNOWN"),
            "historical":meta["raw_sha256"],"exact_probes":len(records),"declined":sum(not r[3] for r in records),
            "interval_inputs":10*M,"hits":sum(summary),"by_sign_exponent":summary,"mismatch":0,
            "trace":sha("host.jsonl.gz"),"plain":digest(raw),"columns":"w dev exact probe",
            "elapsed":round(monotonic()-tic,3),"order":"base declined accepted width Q79 rounded SHA-256 u32le",
            "groups":groups}


if __name__=="__main__":
    report=run()
    save("host.json",report)
    print(report["by_sign_exponent"],report["hits"],report["exact_probes"],report["elapsed"])
