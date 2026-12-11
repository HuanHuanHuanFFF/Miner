"""Native C11 differential, including the real reference on every refused path."""
from collections import Counter, defaultdict
from contextlib import contextmanager
import ctypes as ct
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
import gzip
import json
import os
from pathlib import Path
import struct
import subprocess as sp
from tempfile import TemporaryDirectory
from time import monotonic
from zipfile import ZipFile

from proof import BASE, HERE, HI, LO, NAMES, SIGN, ab, digest, dy, ebin, qb, read_bank, seam, store, val

ROOT=HERE.parents[4]
KIT=ROOT/".runtime/eik-r01"
DEV=HERE.parents[1]/"r05-resume/measurement/artifact-48755072668.zip"
DEV_HASH="23fca8599904704734047723a341e658d65b3854d9b1a923ad7e14457e43c1df"
PINS={"eik.h":"a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca",
      "template.c":"3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"}
FN=("exp","sigmoid","tanh")
NO=(1<<32)-1


def dev():
    assert digest(DEV)==DEV_HASH
    with ZipFile(DEV) as z:
        m,b=[z.read("r05-public-portfolio"+s) for s in (".json",".jsonl.gz")]
    meta=json.loads(m)
    assert meta["source_sha256"]["50"]=="88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
    assert sha256(b).hexdigest()==meta["raw_sha256"]
    hist=defaultdict(dict)
    for a,f,w,y,c in map(json.loads,gzip.decompress(b).splitlines()):
        assert int(w,16) not in hist[a,f]
        hist[a,f][int(w,16)]=(int(y,16),c["50"])
    assert len(hist)==6 and all(len(h)==6728 for h in hist.values())
    return hist,meta


def raw_z(w,f):
    return (w&(SIGN-1))+((1<<23) if f=="tanh" else 0)


def num(w,f):
    return (w>>31)^1 if f=="exp" else 3-(w>>31) if f=="sigmoid" else 4


def input_w(z,f):
    return (z|SIGN,z,z|SIGN,z,z-0x800000)[f]


def backend(f):
    return FN[f//2]


def bind(lib,n,arity):
    f=getattr(lib,n)
    f.argtypes=[ct.c_uint32]*arity
    f.restype=ct.c_uint32
    return f


@contextmanager
def native():
    read_bank()
    for n,h in PINS.items():
        assert digest(KIT/n)==h
    cc=os.environ.get("CC","gcc")
    common=["-std=c11","-O2","-ftrivial-auto-var-init=zero","-ffreestanding","-fno-builtin",
            "-fsanitize=undefined","-fsanitize-undefined-trap-on-error","-include",str(KIT/"eik.h")]
    with TemporaryDirectory(prefix="direct-chart-",dir=ROOT/".runtime") as h:
        tmp=Path(h)
        env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),h)
        c=(HERE/"bank.inc").read_bytes()+(HERE/"core.c").read_bytes()
        c+=b"\n" + b"".join(f"""
uint32_t closed_{f}(uint32_t w)
{{
    uint32_t y=dc_{f}(w);
    return y?y:eik_{f}(w);
}}
""".encode("ascii") for f in FN)
        (tmp/"probe.c").write_bytes(c)
        for n,path in (("probe",tmp/"probe.c"),("exact",KIT/"template.c")):
            hard=["-Wall","-Wextra","-Werror","-pedantic-errors"] if n=="probe" else []
            sp.run([cc,*common,*hard,"-fPIC","-c",str(path),"-o",f"{n}.o"],
                   check=True,cwd=h,env=env,timeout=45)
        d=tmp/("dc.dll" if os.name=="nt" else "dc.so")
        sp.run([cc,"-shared",*(["-static-libgcc"] if os.name=="nt" else []),
                "probe.o","exact.o","-o",str(d)],check=True,cwd=h,env=env,timeout=35)
        lib=ct.CDLL(str(d))
        try:
            yield lib,{"compiler":sp.check_output([cc,"--version"],text=True).splitlines()[0],
                       "flags":common,"fixed_header_ref_hashes":PINS,"linked_source_sha256":sha256(c).hexdigest()}
        finally:
            import _ctypes
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(lib._handle)


def geom(z,cut):
    # Direct positive Decimal exp enclosure followed by exact rational maps.
    t=int(z<cut)
    l,h=ab(val(z),t)
    e=ebin(l)
    assert e==ebin(h)
    s=dy(24-e)
    m=(l*s)//1
    assert m==(h*s)//1
    p=((e-BASE[(z>>23)-122])<<29)|((m-(1<<24))<<5)
    return p,F(m)/s,F(m+1)/s,t


def projections(a,t):
    if t:
        q=(1-a)/(1+a)
        return (q,1/q,(1-a)/2,(1+a)/2,a)
    d=1/(1+a)
    return (a,1/a,1-d,d,2*d-1)


def rn(x,tie=0):
    e=ebin(x)
    r=x*dy(23-e)
    b=r//1
    v=round(r) if r.denominator!=2 else b+int(tie>0 or (tie==0 and b&1))
    return ((e+126)<<23)+v


def boundaries():
    c=seam()
    boundary=set()
    for a in (LO,HI,c,*[LO+(e<<23) for e in range(8)]):
        boundary.update(range(a-3,a+4))
    # Exercise the actual switch of every physical row and all raw neighbors
    # of every channel's true normalization seam.
    for j in range(2,513):
        z=F(j,64)
        e=ebin(z)
        w=((e+126)<<23)+int(z*dy(23-e))
        assert val(w)==z
        boundary.update(range(w-2,w+3))
    for t in (1,0):
        lo,hi=(LO,c) if t else (c,HI)
        for k in range(-12,-1):
            a,b=lo,hi
            while a<b:
                m=(a+b)//2
                l,h=ab(val(m),t)
                assert (h<dy(k))^(l>dy(k))
                if (l>dy(k)) if t else (h<dy(k)):
                    b=m
                else:
                    a=m+1
            if lo<a<hi:
                boundary.update(range(a-4,a+5))
    # A p25 chart seam is not necessarily an output seam. Include all first
    # crosses of a real output power of two for every distinct requested map.
    @lru_cache(None)
    def pbox(z):
        l,h=qb(val(z))
        return tuple(tuple(sorted((x,y))) for x,y in zip(projections(l,0),projections(h,0),strict=True))
    outs=[]
    for i in range(5):
        inc=i in (1,3,4)
        for k in range(-13,14):
            t=dy(k)
            a,b=LO,HI
            while a<b:
                m=(a+b)//2
                l,h=pbox(m)[i]
                assert (h<t)^(l>t)
                if (l>t) if inc else (h<t):
                    b=m
                else:
                    a=m+1
            if LO<a<HI:
                before=pbox(a-1)[i]
                after=pbox(a)[i]
                assert before[1]<t<after[0] if inc else after[1]<t<before[0]
                outs.append([NAMES[i],k,f"{a:08x}"])
                boundary.update(range(a-4,a+5))
    assert ["tanh",-1,"3f8c9f54"] in outs and ["sigmoid-",-3,"3ff91396"] in outs
    boundary.add(0x40018000) # Independent table-identity control.
    return boundary,outs


def test():
    c=seam()
    read_bank()
    tiles=[LO+(i<<23)+j for i in range(8) for j in (0x118000,0x694000)]
    natural=[w for a in tiles for w in range(a,a+4096)]
    natural_set=set(natural)
    boundary,output_seams=boundaries()
    hist,m=dev()
    h=defaultdict(Counter)
    before=monotonic()
    with native() as (lib,env):
        ph,pack,decode=(bind(lib,"dc_"+n,k) for n,k in (("phase",1),("packet",1),("decode",3)))
        first_good=None
        exact={f:bind(lib,"eik_"+f,1) for f in FN}
        cand={f:bind(lib,"dc_"+f,1) for f in FN}
        closed={f:bind(lib,"closed_"+f,1) for f in FN}
        ledger=[]
        for z in (*natural,*sorted(boundary-natural_set)):
            k="natural" if z in natural_set else "edges"
            geomd=geom(z,c) if LO<=z<HI else None
            u=ph(z)
            pkt=pack(z)
            h[k]["z_words"]+=1
            if u!=NO:
                assert geomd and u==geomd[0],hex(z)
                h[k]["phase_hits"]+=1
            if pkt!=NO:
                if first_good is None:
                    first_good=z,pkt
                assert u==pkt&~31
                h[k]["packet_hits"]+=1
                h[k]["packet_nonzero_flags"]+=bool(pkt&31)
                _,left,right,t=geomd
                sg=tuple(1 if (26 if t else 5)>>i&1 else -1 for i in range(5))
                lv=[rn(x,s) for x,s in zip(projections(left,t),sg,strict=True)]
                rv=[rn(x,-s) for x,s in zip(projections(right,t),sg,strict=True)]
                assert all(abs(a-b)<=1 for a,b in zip(lv,rv,strict=True)),hex(z)
            for f in range(5):
                b=backend(f)
                w=input_w(z,f)
                v=cand[b](w)
                q=exact[b](w)
                assert not v or v==q,(hex(z),f,hex(v),hex(q))
                if pkt!=NO:
                    expect=(rv if pkt>>f&1 else lv)[f]
                    assert v==decode(z,pkt,f)==q==expect
                why="hit" if v else "phase" if u==NO else "side"
                h[k+":"+NAMES[f]][why]+=1
        assert first_good is not None and decode(*first_good,32)==0 and decode(first_good[0],NO,4)==0
        for f in FN:
            for w,(old,n) in hist["rv32im",f].items():
                ex,v=exact[f](w),cand[f](w)
                assert ex==old and (not v or v==ex)
                assert closed[f](w)==ex
                z=raw_z(w,f)
                stage="outside" if not LO<=z<HI else "phase" if ph(z)==NO else "hit" if v else "side"
                prime=(z<c and num(w,f)>=2) or (z>=c and num(w,f)==0)
                h["dev:"+f][stage]+=1
                if v:
                    h["dev:"+f]["affine_hit"]+=prime
                ledger.append([f,f"{w:08x}",f"{z:08x}",stage,bool(prime),f"{ex:08x}",f"{v:08x}",n])
    raw="".join(json.dumps(r,separators=(",",":"))+"\n" for r in ledger).encode("ascii")
    gz=gzip.compress(raw,mtime=0)
    (HERE/"host-dev.jsonl.gz").write_bytes(gz)
    out={"host":env,"source_bindings":{n:digest(HERE/n) for n in ("core.c","bank.inc","proof.json","check.py")},
         "tiles":[[f"{v:08x}",4096] for v in tiles],
         "all_output_power_crossings":[*output_seams],"boundary_words_sha256":
             sha256(struct.pack(f"<{len(boundary)}I",*sorted(boundary))).hexdigest(),
         "counts":{k:dict(v) for k,v in h.items()},"dev_member_trace_sha256":m["raw_sha256"],
         "archive_sha256":DEV_HASH,"rows":len(ledger),
         "reference_calls_including_actual_closed_fallbacks":
             5*h["natural"]["z_words"]+5*h["edges"]["z_words"]+len(ledger)+sum(r[3]!="hit" for r in ledger),
         "native_actual_closed_fallbacks":sum(r[3]!="hit" for r in ledger),
         "trace_sha256":sha256(gz).hexdigest(),"trace_raw_sha256":sha256(raw).hexdigest(),
         "wall_seconds":round(monotonic()-before,3)}
    store(HERE/"check.json",out)
    print(out["counts"],flush=True)


if __name__=="__main__":
    test()
