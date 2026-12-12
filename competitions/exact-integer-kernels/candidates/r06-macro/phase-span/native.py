"""Natural strata counts on whole domains; exact-c on boundaries and developer grid."""
import _ctypes
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import struct
import subprocess as sp
from tempfile import TemporaryDirectory
from build import HERE, PINS, FN, LO, M, N, D, host, stamp, sha, dump

BODY=b"""
uint32_t sweep(uint32_t f,uint32_t lo,uint32_t *counts) {
    for (uint32_t i=0;i<33554432u;i++) {
        uint32_t v=span(lo+i,f,0u);
        if (!v || v!=span(lo+i,f,1u)) return lo+i;
        if (v!=1u) counts[i>>17]++;
    }
    return 0u;
}
uint32_t closed(uint32_t w,uint32_t f){
    uint32_t y=span(w,f,0u);
    return y>=2u?y:f==0u?eik_exp(w):f==1u?eik_sigmoid(w):eik_tanh(w);
}
"""


def check(tmp,source,old):
    cc=os.getenv("CC","gcc")
    env={**os.environ,**dict.fromkeys(("TEMP","TMP","TMPDIR"),str(tmp))}
    dll=tmp/("probe.dll" if os.name=="nt" else "probe.so")
    opts=["-std=c11","-O2","-ffreestanding","-fno-builtin","-fsanitize=undefined",
          "-fsanitize-undefined-trap-on-error","-shared"]
    if os.name!="nt": opts.append("-fPIC")
    assert all(sha((host.KIT/p).read_bytes())==h for p,h in host.PINS.items())
    sp.run([cc,*opts,"-include",str(host.KIT/"eik.h"),str(host.KIT/"template.c"),"-x","c","-","-o",str(dll)],
           cwd=tmp,env=env,input=source,check=True,timeout=15)
    lib=ct.CDLL(str(dll))
    counts={}
    rows=[]
    try:
        def link(n,argc):
            fn=getattr(lib,n)
            fn.argtypes,fn.restype=[ct.c_uint32]*argc,ct.c_uint32
            return fn
        lib.sweep.argtypes=[ct.c_uint32,ct.c_uint32,ct.POINTER(ct.c_uint32)]
        lib.sweep.restype=ct.c_uint32
        probe,closed=link("span",3),link("closed",2)
        for i,f in enumerate(FN):
            words=set(old["rv32im",f])
            hits=(ct.c_uint32*256)()
            error=lib.sweep(i,LO[i],hits)
            assert not error,hex(error)
            counts[f]=list(hits)
            ref=link("eik_"+f,1)
            for j in range(513):
                w0=LO[i]+j*N
                words.update(w0+k for k in (-1,0,1,N//4,N//2-1,N//2,3*N//4))
            for w in sorted(words):
                y=ref(w)
                a,b=probe(w,i,0),probe(w,i,1)
                assert a==b and (a<2 or a==y) and closed(w,i)==y,(f,hex(w),hex(a),hex(y))
                rows.append((i,w,y,a))
    finally:
        if os.name=="nt": _ctypes.FreeLibrary(lib._handle)
        else: _ctypes.dlclose(lib._handle)
    ccver=sp.check_output([cc,"--version"],cwd=tmp,env=env,text=True,timeout=8).splitlines()[0]
    return rows,counts,{"cc":ccver,"flags":opts}


def main():
    start=stamp()
    old,dev,pins=host.history()
    b=(HERE/"bank.bin").read_bytes()
    assert sha(b)==json.loads((HERE/"design.json").read_bytes())["table"]
    table=("static const struct pair bank[1536]={\n"+",\n".join(
        "{%du,%du}"%p for p in struct.iter_unpack("<II",b))+"};\n").encode()
    source=(HERE/"core.c").read_bytes().replace(b"/* TABLE */",table)+BODY
    (HERE/"generated.c").write_bytes(source)
    with TemporaryDirectory(dir=HERE) as tmp:
        rows,counts,opts=check(Path(tmp),source,old)
    flow=gzip.compress(b"".join(struct.pack("<4I",*r) for r in rows),mtime=0)
    (HERE/"host.u32le.gz").write_bytes(flow)
    dump("host.json",{"start":start,"finish":stamp(),"columns":["f","w","ref","probe"],"grid":len(rows),
         "files":{n:sha((HERE/n).read_bytes()) for n in
         ("bank.bin","design.json","native.py","generated.c","core.c","host.u32le.gz")},
         "kit":host.PINS,"helpers":PINS,"developer":pins,**opts,"sweep":3*D,
         "fallback_calls":sum(r[3]<2 for r in rows),"hits_per_stratum":counts})
    print(start,stamp(),len(rows),[sum(counts[f]) for f in FN])


if __name__=="__main__":
    main()
