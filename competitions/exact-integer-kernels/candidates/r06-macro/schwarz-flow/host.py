"""Four binades per sign; widen the independent Q79 oracle to exp(8)."""
import _ctypes
import ctypes as ct
from fractions import Fraction as F
import gzip
import json
import os
from pathlib import Path
import subprocess as sp
from tempfile import TemporaryDirectory
from time import monotonic

from solve import HERE,S,M,N,BASE,FN,ARCH,MODES,digest,sha,save,prior

L=1<<17
DRIVER=b"""
uint32_t test(uint32_t f,uint32_t w,uint32_t k) { return flow(w,f,k); }
uint32_t hand(uint32_t f,uint32_t w,uint32_t k) {
    uint32_t y=flow(w,f,k);
    return y ? y : f==0u ? eik_exp(w) : f==1u ? eik_sigmoid(w) : eik_tanh(w);
}
uint32_t second(uint32_t w,const uint32_t *answers,uint32_t *counts) {
    for (uint32_t i=0;i<131072;i++) {
        for (uint32_t g=0;g<6;g++) {
            uint32_t x=(w+i)|((g&1u)<<31);
            uint32_t r=flow(x,g>>1,0);
            uint32_t y=answers[((g<5u?g:4u)<<17)+i]|(g==5u?0x80000000u:0u);
            if (r && r!=y) return 1u;
            counts[g]+=(r!=0u);
        }
    }
    return 0u;
}
"""


def seed(w):
    q=1<<168
    def floor(x):
        assert 0<x<8
        x/=128
        a=c=q
        for i in range(1,44):
            c=c*x.numerator//(x.denominator*i)
            a+=c
        b=a+87
        for _ in range(7):
            a,b=a*a//q,-(-b*b//q)
        assert a>>89==b>>89
        return a>>89
    u=F(2)**((w>>23)-127)/M
    out=[]
    for j in (1,2):
        a=floor(u*j*(M+w%M))
        b=floor(u*j)-(1<<79)
        assert b+1<1<<61 and a<1<<91
        out.extend((a>>64,a%(1<<64),b))
    return out


def run():
    tic=monotonic()
    d=json.loads((HERE/"design.json").read_bytes())
    assert sha("solve.py")==d["driver"] and sha("PLAN.md")==d["plan"]
    assert all(sha(n)==v for n,v in d["files"].items())
    h=prior().base().helper("fused-coordinate/test.py")
    dev,meta=h.dev()
    grid={(f,w) for f in range(3) for w in dev[ARCH[0],f]}
    calls=grid.copy()
    old=HERE.parent/"cubic-fork"
    assert sha(old/"check.c")=="93c85f2fb264b9b812bd5d23742dde4d0afe26b7746d64af1ce99f91a5be12e0"
    assert sha(old/"host.json")=="1914ce79de9e95957a8770d48f333479a8da32f373ec39a5c047e23c5cc85b21"
    previous=json.loads((old/"host.json").read_bytes())["by_layer"]
    helper=(old/"check.c").read_bytes().split(b"uint32_t probe(")[0]
    helper=helper.replace(b"(big)64<<79",b"(big)4096<<79").replace(b"(big)8<<79",b"(big)64<<79")
    tables=b"".join((HERE/(n+".inc")).read_bytes() for n in MODES)
    src=(HERE/"core.c").read_bytes().replace(b"/* TABLE */",tables)
    src+=b"\n#define fork_eval(w,f) flow((w),(f),1u)\n"+helper+DRIVER
    assert all(sha(h.KIT/n)==v for n,v in h.REF.items())
    flags=[*h.FLAGS,"-static-libgcc"]
    layers=[]
    rows=[]
    with TemporaryDirectory(dir=HERE) as tmp:
        path=Path(tmp)
        lib=path/("check.dll" if os.name=="nt" else "check.so")
        sp.run(["gcc",*flags,"-include",str(h.KIT/"eik.h"),"-x","c","-",str(h.KIT/"template.c"),
                "-o",str(lib)],input=src,cwd=path,check=True,timeout=45,
               env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),tmp))
        dll=ct.CDLL(str(lib))
        try:
            u=ct.c_uint32
            P=ct.POINTER(u)
            for sym,args in (("check",[u,ct.POINTER(ct.c_uint64),P,P]),("second",[u,P,P]),
                             ("test",[u,u,u]),("hand",[u,u,u]),*(("eik_"+n,[u]) for n in FN)):
                f=getattr(dll,sym)
                f.restype=u
                f.argtypes=args
            values=(u*(5*L))()
            view=memoryview(values).cast("B")
            for i in range(256):
                w=BASE+i*L
                a,b=(u*6)(),(u*6)()
                err=dll.check(w,(ct.c_uint64*6)(*seed(w)),b,values)
                assert not err and dll.second(w,values,a)==0,(i,err)
                hashes=[]
                for g in range(5):
                    hashes.append(digest(view[g*L*4:(g+1)*L*4]))
                    x=w+(g%2)*S
                    for j in (0,L//2,L-1):
                        assert values[g*L+j]==getattr(dll,"eik_"+FN[g//2])(x+j)
                if i<192:
                    assert previous[i]["hashes"]==hashes
                layers.append({"w":w,"hits":[list(a),list(b)],"hashes":hashes})
            for i in range(64):
                for s in (0,S):
                    w=BASE+i*N+s
                    for f in range(3):
                        calls.update((f,w+j) for j in (-1,0,1,N//2-1,N//2,N//2+1,N-1,N))
                        calls.update((f,w+j) for j in range(0,N,27383))
            for f,w in sorted(calls):
                y=getattr(dll,"eik_"+FN[f])(w)
                zs=[dll.test(f,w,k) for k in (0,1)]
                assert all(z in (0,y) and dll.hand(f,w,k)==y for k,z in enumerate(zs))
                if (f,w) in grid:
                    assert all(dev[a,f][w][0]==y for a in ARCH)
                rows.append([f,w,(f,w) in grid,y,*zs])
        finally:
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(dll._handle)
    raw="".join(json.dumps(r,separators=(",",":"))+"\n" for r in rows).encode()
    (HERE/"host.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    return {"driver":sha("host.py"),"core":sha("core.c"),"design":sha("design.json"),"tu":digest(src),
            "oracle":sha(old/"check.c"),"previous":sha(old/"host.json"),"matched":192*5,
            "compiler":sp.check_output(["gcc","--version"]).decode().splitlines()[0],"flags":flags,"refs":h.REF,
            "population":24*M,"totals":[list(map(sum,zip(*(r["hits"][k] for r in layers)))) for k in (0,1)],
            "grid":meta["raw_sha256"],"probes":len(rows),"mismatch":0,"columns":"f w dev ref direct fold",
            "fallbacks":[sum(not r[j] for r in rows) for j in (4,5)],"trace":sha("host.jsonl.gz"),"plain":digest(raw),
            "seconds":round(monotonic()-tic,3),"layers":layers}


if __name__=="__main__":
    h=run()
    save("host.json",h)
    print(h["totals"],[sum(v) for v in h["totals"]],h["probes"],h["fallbacks"],h["seconds"])
