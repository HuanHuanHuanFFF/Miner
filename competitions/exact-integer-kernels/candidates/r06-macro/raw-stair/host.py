"""Native C high vs low split, natural grid and template fallback."""
import _ctypes
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import struct
import subprocess as sp
import sys
from tempfile import TemporaryDirectory
from bank import HERE, FN, START, M, N, S, sha, dump, stamp

KIT=HERE.parents[4]/".runtime/eik-r01"
PINS={"template.c":"3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df",
      "eik.h":"a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"}


def history():
    p=HERE.parent/"bitstream-engine"
    pins={"budget.py":"d8a1207bff986a337458e1c8b4e875bd3da15aa3a7620fffbc607d9e125e3fd6",
          "screen.py":"ff87b2de7a5bdb5b77b6e05574c145dbb32a260d8703eb6119ff78c79875cb81"}
    assert all(sha((p/n).read_bytes())==h for n,h in pins.items())
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(p))
    import budget as dev
    sys.path.pop(0)
    d,trace=dev.history()
    return d,dev,{"loader":pins,"source":dev.REF,"archive":dev.ZIP_SHA,"trace":trace}


DRIVER=b"""
uint32_t sweep(uint32_t *n) {
    for (uint32_t j=0;j<6;j++) {
        uint32_t w0=0x3f800000u+((j&1u)<<31);
        for (uint32_t t=0;t<8388608u;t++) {
            uint32_t w=w0+t;
            uint32_t a=raw_eval(w,j>>1,0,0), b=raw_eval(w,j>>1,0,1);
            if (a!=b || !a) return w;
            if (a!=1u) n[j]++;
        }
    }
    return 0;
}
uint32_t closed(uint32_t w,uint32_t f){
    uint32_t y=raw_eval(w,f,0,1);
    return y>=2u?y:f==0u?eik_exp(w):f==1u?eik_sigmoid(w):eik_tanh(w);
}
"""


def exercise(tmp,src,old):
    cc=os.getenv("CC","gcc")
    env={**os.environ,**dict.fromkeys(("TEMP","TMP","TMPDIR"),str(tmp))}
    dll=tmp/("probe.dll" if os.name=="nt" else "probe.so")
    opts=["-std=c11","-O2","-ffreestanding","-fno-builtin","-fsanitize=undefined",
          "-fsanitize-undefined-trap-on-error","-shared"]
    if os.name!="nt": opts.append("-fPIC")
    assert all(sha((KIT/p).read_bytes())==h for p,h in PINS.items())
    sp.run([cc,*opts,"-include",str(KIT/"eik.h"),str(KIT/"template.c"),"-x","c","-","-o",str(dll)],
           cwd=tmp,env=env,input=src,check=True,timeout=15)
    lib=ct.CDLL(str(dll))
    hits=(ct.c_uint32*6)()
    rows=[]
    try:
        def link(n,argc):
            fn=getattr(lib,n)
            fn.argtypes,fn.restype=[ct.c_uint32]*argc,ct.c_uint32
            return fn
        lib.sweep.argtypes=[ct.POINTER(ct.c_uint32)]
        lib.sweep.restype=ct.c_uint32
        error=lib.sweep(hits)
        assert not error,hex(error)
        probe=link("raw_eval",4)
        closed=link("closed",2)
        for i,f in enumerate(FN):
            ref=link("eik_"+f,1)
            words=set(old["rv32im",f])
            for sign in (0,S):
                for row in range(129):
                    a=START+sign+row*N
                    words.update(a+o for o in (-1,0,1,513,16384,32767,32768,49152,65023))
            for w in sorted(words):
                y=ref(w)
                a,b=probe(w,i,0,0),probe(w,i,1,0)
                assert probe(w,i,0,1)==a and probe(w,i,1,1)==b
                assert (a<2 or a==y) and (b<2 or b==y) and closed(w,i)==y
                rows.append([i,w,y,a,b])
    finally:
        if os.name=="nt": _ctypes.FreeLibrary(lib._handle)
        else: _ctypes.dlclose(lib._handle)
    ccver=sp.check_output([cc,"--version"],cwd=tmp,env=env,text=True,timeout=8).splitlines()[0]
    return rows,tuple(hits),{"cc":ccver,"flags":opts}


def main():
    start=stamp()
    old,_,historypins=history()
    b=(HERE/"bank.bin").read_bytes()
    assert sha(b)==json.loads((HERE/"bank.json").read_bytes())["sha256"]
    table=("static const struct pair bank[645]={\n"+",\n".join(
        "{%d,%du}"%(a,t) for a,t in struct.iter_unpack("<iI",b))+"};").encode()
    src=(HERE/"core.c").read_bytes().replace(b"/* TABLE */",table)+DRIVER
    (HERE/"generated.c").write_bytes(src)
    with TemporaryDirectory(dir=HERE) as tmp:
        rows,hits,cc=exercise(Path(tmp),src,old)
    flow=gzip.compress(b"".join(struct.pack("<5I",*r) for r in rows),mtime=0)
    (HERE/"host.u32le.gz").write_bytes(flow)
    doc={"start":start,"finish":stamp(),"pins":PINS,"dev":historypins,**cc,
         "inputs":{n:sha((HERE/n).read_bytes()) for n in ("host.py","core.c","bank.bin","generated.c")},
         "grid_checked":len(rows),"closed_fallbacks":sum(r[3]<2 for r in rows),
         "full_high_vs_split":6*M,"full_hits":hits,"grid":sha(flow),
         "columns":["f","word","ref","paired","negative"]}
    dump("host.json",doc)
    print(start,stamp(),hits,len(rows),doc["closed_fallbacks"])


if __name__=="__main__":
    main()
