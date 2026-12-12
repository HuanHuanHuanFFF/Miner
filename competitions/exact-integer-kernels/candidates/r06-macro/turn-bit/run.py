"""Fully enumerate natural cold calls before searching for modular carry selectors."""
import _ctypes
import ctypes as ct
from contextlib import contextmanager
from fractions import Fraction as F
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import struct
import subprocess as sp
import sys
from tempfile import TemporaryDirectory
from time import monotonic

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
SRC=ROOT/"phase-span"
L,M,S=1<<17,1<<23,1<<31
FN=("exp","sigmoid","tanh")
U=ct.c_uint32
W=ct.c_uint64
P=ct.POINTER(U)
PINS={"phase-span/SHA256SUMS":"52978b28d707d3549eb67fb9e396e33752048907ab46bd5814976f5a1c58be02",
      "cubic-fork/check.c":"93c85f2fb264b9b812bd5d23742dde4d0afe26b7746d64af1ce99f91a5be12e0",
      "telescoping-axis/host.json":"45eae56d9cad7b9dfad24ad5d4d24af7df0b9e58b14ab9e3126df188a6223746"}


def digest(b):
    return sha256(b).hexdigest()


def sha(n):
    return digest((HERE/n).read_bytes())


def save(n,x):
    (HERE/n).write_bytes((json.dumps(x,indent=2)+"\n").encode())


def seed(w):
    q=1<<160
    def val(x):
        assert 0<x<2
        y=a=q
        for i in range(1,41):
            y=y*x.numerator//(64*i*x.denominator)
            a+=y
        b=a+81
        for _ in range(6):
            a,b=a*a//q,-(-b*b//q)
        assert a>>81==b>>81
        return a>>81
    step=F(1,1<<(150-(w>>23)))
    v=[]
    for k in (1,2):
        a=val(step*(M+w%M)*k)
        v.extend((a>>64,a%(1<<64),val(step*k)-(1<<79)))
    return v


@contextmanager
def native(extra=b""):
    assert all(sha(ROOT/n)==z for n,z in PINS.items())
    for line in (SRC/"SHA256SUMS").read_text().splitlines():
        h,n=line.split(maxsplit=1)
        assert sha(SRC/n)==h
    h=json.loads((ROOT/"telescoping-axis/host.json").read_bytes())
    kit=HERE.parents[4]/".runtime/eik-r01"
    assert all(sha(kit/n)==v for n,v in h["references"].items())
    bank=list(struct.iter_unpack("<II",(SRC/"carry/bank.bin").read_bytes()))
    text=("static const struct pair bank[768]={"+",".join("{%du,%du}"%r for r in bank)+"};").encode()
    core=(SRC/"carry/core.c").read_bytes().replace(b"/* TABLE */",text)
    oracle=(ROOT/"cubic-fork/check.c").read_bytes().split(b"uint32_t probe(")[0]
    src=b"\n".join((core,b"#define fork_eval(w,f) 0u",oracle,(HERE/"turn.c").read_bytes(),
                    (HERE/"census.c").read_bytes(),extra))
    flags=[*h["flags"],"-static-libgcc"]
    with TemporaryDirectory(dir=HERE) as tmp:
        lib=Path(tmp)/("solve.dll" if os.name=="nt" else "solve.so")
        sp.run(["gcc",*flags,"-include",str(kit/"eik.h"),"-x","c","-",str(kit/"template.c"),"-o",str(lib)],
               input=src,cwd=tmp,check=True,timeout=39,env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),tmp))
        dll=ct.CDLL(str(lib))
        try:
            for name,args in (("check",[U,ct.POINTER(W),P,P]),("constraints",[U,U,P,P,P]),
                              ("solve",[U,U,P,ct.POINTER(W),P,U]),*(("eik_"+n,[U]) for n in FN)):
                f=getattr(dll,name)
                f.restype=U
                f.argtypes=args
            yield dll,{"source":digest(src),"flags":flags,"kit":h["references"],
                       "gcc":sp.check_output(["gcc","--version"]).decode().splitlines()[0]}
        finally:
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(dll._handle)


def gather(dll,g,i):
    lo=(0x3d000000,0x3d800000,0x3c800000)[g]
    j=i if g==2 else 255-i
    w=lo+j*L
    answers=(U*(5*L))()
    err=dll.check(w,(W*6)(*seed(w)),(U*6)(),answers)
    assert not err,(g,i,err)
    addr=ct.cast(ct.byref(answers,(1,3,4)[g]*4*L),P)
    q=(U*(4*L))()
    hist=(U*4)()
    assert dll.constraints(g,i,addr,q,hist)==0 and sum(hist)==L
    for m in (0,L//2,L-1):
        y=getattr(dll,"eik_"+FN[g])(w+S+m)
        assert y==addr[m]+S*(g==2)
    return q,list(hist),digest(ct.string_at(addr,L*4))


def search(dll,g,q,n,mode,cap=0):
    bits=30+int(g==2)
    stats=(W*7)()
    tape=(U*(4*cap))()
    a=ct.cast(ct.byref(q,mode*8*L),P)
    result=dll.solve(n,bits,a,stats,tape,cap)
    assert result in (0,1) and (result or stats[2]==1<<bits)
    return [result,*stats],bytes(tape)[:16*min(stats[4],cap)]


def main(smoke):
    start=monotonic()
    h=json.loads((SRC/"carry/host.json").read_bytes())
    compare=json.loads((ROOT/"telescoping-axis/host.json").read_bytes())["groups"]
    rows=[]
    tapes=bytearray()
    with native() as (dll,build):
        for g in range(3):
            for i in ((9,133,222) if smoke else range(256)):
                q,counts,fp=gather(dll,g,i)
                j=i if g==2 else 255-i
                assert h["hits_per_stratum"][FN[g]][j]==counts[0]
                if g==0:
                    assert compare[j][-1]==fp
                r={"chart":g,"i":i,"truth":fp,"counts":counts,"solve":[]}
                n=sum(counts[2:])
                if n:
                    for mode in (0,1):
                        cap=65536 if i==133 else 0
                        s,b=search(dll,g,q,n,mode,cap)
                        r["solve"].append(s)
                        if cap:
                            assert s[5]<=cap
                            tapes.extend(b)
                rows.append(r)
                if smoke:
                    print(g,i,counts,r["solve"],flush=True)
    if smoke:
        print("diagnostic",monotonic()-start)
        return
    summary=[]
    for g in range(3):
        data=[r for r in rows if r["chart"]==g]
        totals=list(map(sum,zip(*(r["counts"] for r in data))))
        summary.append({"population":totals,"enabled":sum(bool(r["solve"]) for r in data),
                        "feasible":[sum(r["solve"][k][0] for r in data if r["solve"]) for k in (0,1)]})
    (HERE/"samples.u32le.gz").write_bytes(gzip.compress(bytes(tapes),mtime=0))
    d={"driver":sha("run.py"),"files":{n:sha(n) for n in ("PLAN.md","turn.c","census.c")},"parents":PINS,
       "build":build,"time_seconds":round(monotonic()-start,3),"grid":"256 rows per chart, 131072 words per row",
       "classes":"hit blank guard_keep guard_turn","variants":"no product; restore low product",
       "search_columns":"feasible nodes constraints excluded digest leaves A B",
       "samples":sha("samples.u32le.gz"),"exact_calls":len(rows)*3,"summary":summary,"rows":rows}
    save("result.json",d)
    print(summary,d["time_seconds"])


if __name__=="__main__":
    main("--smoke" in sys.argv)
