"""Independent Q79 truth on 257 strata, both exact arithmetic lowerings and both signs."""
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

from synth import HERE,BASE,LO,N,M,S,ARCH,FN,sha,digest,save,helper

L=N//2
DRIVER=b"""
uint32_t test(uint32_t w,uint32_t f) { return lattice(w,f,0); }
uint32_t hand(uint32_t w,uint32_t f) {
    uint32_t y=lattice(w,f,1);
    return y>1u ? y : f==2u ? eik_tanh(w) : f==1u ? eik_sigmoid(w) : eik_exp(w);
}
uint32_t compare(uint32_t w,const uint32_t *truth,uint32_t *counts)
{
    for (uint32_t j=0;j<131072;j++) {
        for (uint32_t g=0;g<6;g++) {
            uint32_t v=(w+j)|((g&1u)<<31);
            uint32_t x=lattice(v,g>>1,0);
            uint32_t ans=truth[((g==5u?4u:g)<<17)+j]|(g==5u?0x80000000u:0u);
            if (x!=lattice(v,g>>1,1) || (x>1u && x!=ans)) return v;
            ++counts[g*3u+(x>1u?2u:x)];
        }
    }
    return 0u;
}
"""


def seed(w):
    p=1<<168
    def q(x):
        assert 0<x<8
        x/=128
        v=y=p
        for i in range(1,44):
            v=v*x.numerator//(i*x.denominator)
            y+=v
        z=y+87
        for _ in range(7):
            y,z=y*y//p,-(-z*z//p)
        assert y>>89==z>>89
        return y>>89
    h=F(1,1<<(150-w//M))
    result=[]
    for j in (1,2):
        a=q(j*h*(M+w%M))
        d=q(j*h)-(1<<79)
        assert 0<d+1<1<<61
        result.extend((a>>64,a%(1<<64),d))
    return result


def run():
    start=monotonic()
    d=json.loads((HERE/"design.json").read_bytes())
    assert sha("synth.py")==d["script"] and sha("bank.inc")==d["inc"] and sha("bank.bin")==d["bin"]
    h=helper().prior().base().helper("fused-coordinate/test.py")
    dev,meta=h.dev()
    assert all(sha(h.KIT/n)==v for n,v in h.REF.items())
    grid={(f,w) for f in range(3) for w in dev[ARCH[0],f]}
    calls=grid.copy()
    previous=HERE.parent/"schwarz-flow/host.json"
    oracle=HERE.parent/"cubic-fork/check.c"
    assert sha(previous)=="323c80b80695753f3681895aed5baf968aa3976dbcdff2f80e3ce448c80ed928"
    assert sha(oracle)=="93c85f2fb264b9b812bd5d23742dde4d0afe26b7746d64af1ce99f91a5be12e0"
    old={r["w"]:r["hashes"] for r in json.loads(previous.read_bytes())["layers"]}
    code=oracle.read_bytes().split(b"uint32_t probe(")[0]
    code=code.replace(b"(big)64<<79",b"(big)4096<<79").replace(b"(big)8<<79",b"(big)64<<79")
    src=(HERE/"core.c").read_bytes().replace(b"/* TABLE */",(HERE/"bank.inc").read_bytes())
    src+=b"\n#define fork_eval(w,f) 0u\n"+code+DRIVER
    flags=[*h.FLAGS,"-static-libgcc"]
    rows=[]
    layers=[]
    with TemporaryDirectory(dir=HERE) as tmp:
        lib=Path(tmp)/("probe.dll" if os.name=="nt" else "probe.so")
        sp.run(["gcc",*flags,"-include",str(h.KIT/"eik.h"),"-x","c","-",str(h.KIT/"template.c"),
                "-o",str(lib)],check=True,input=src,cwd=tmp,env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),tmp),timeout=40)
        dll=ct.CDLL(str(lib))
        try:
            u=ct.c_uint32
            p=ct.POINTER(u)
            for name,args in (("test",[u,u]),("hand",[u,u]),("compare",[u,p,p]),
                              ("check",[u,ct.POINTER(ct.c_uint64),p,p]),*(("eik_"+n,[u]) for n in FN)):
                proc=getattr(dll,name)
                proc.restype=u
                proc.argtypes=args
            values=(u*(5*L))()
            view=memoryview(values).cast("B")
            for w in range(LO,BASE+4*M,L):
                votes=(u*6)()
                hist=(u*18)()
                err=dll.check(w,(ct.c_uint64*6)(*seed(w)),votes,values)
                assert err==0,(hex(w),err)
                bad=dll.compare(w,values,hist)
                assert not bad,hex(bad)
                counts=[hist[i:i+3] for i in range(0,18,3)]
                assert all(sum(r)==L for r in counts)
                hashes=[digest(view[i*4*L:(i+1)*4*L]) for i in range(5)]
                if w>=BASE:
                    assert old.pop(w)==hashes
                for g in range(5):
                    x=w+(g%2)*S
                    for j in (0,L//2,L-1):
                        assert getattr(dll,"eik_"+FN[g//2])(x+j)==values[g*L+j]
                layers.append({"w":w,"price":counts,"hashes":hashes})
            assert not old
            for g in range(6):
                for i in range(129):
                    w=LO+i*N+(g%2)*S
                    calls.update((g//2,w+t) for t in (-1,0,1,L-1,L,L+1,N-1))
                    calls.update((g//2,w+t) for t in range(0,N,16871))
            for f,w in sorted(calls):
                y=getattr(dll,"eik_"+FN[f])(w)
                x=dll.test(w,f)
                assert (x<2 or x==y) and dll.hand(w,f)==y
                assert bool(x)==(LO<=w%S<LO+4*M)
                if (f,w) in grid:
                    assert all(dev[a,f][w][0]==y for a in ARCH)
                rows.append([f,w,(f,w) in grid,y,x])
        finally:
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(dll._handle)
    data="".join(json.dumps(r,separators=(",",":"))+"\n" for r in rows).encode()
    (HERE/"host.jsonl.gz").write_bytes(gzip.compress(data,mtime=0))
    return {"driver":sha("host.py"),"core":sha("core.c"),"design":sha("design.json"),"tu":digest(src),
            "flags":flags,"compiler":sp.check_output(["gcc","--version"]).decode().splitlines()[0],"refs":h.REF,
            "history":meta["raw_sha256"],"previous":sha(previous),"oracle":sha(oracle),"matched":1280,
            "sweep":len(layers)*L*6,"wrong":0,"counts":[list(map(sum,zip(*(r["price"][g] for r in layers)))) for g in range(6)],
            "probes":len(rows),"handoffs":sum(r[4]<2 for r in rows),"trace":sha("host.jsonl.gz"),"plain":digest(data),
            "columns":"f w dev ref result","elapsed":round(monotonic()-start,3),"layers":layers}


if __name__=="__main__":
    d=run()
    save("host.json",d)
    print(d["counts"],d["sweep"],d["probes"],d["elapsed"])
