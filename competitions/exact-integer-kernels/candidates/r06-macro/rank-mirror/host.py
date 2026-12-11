"""Match all three modes against independent Q79 and existing exact-c hashes."""
import _ctypes
import ctypes as ct
import gzip
from importlib import util
import json
import os
from pathlib import Path
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

from lift import MODES,expand
from synth import HERE,LO,M,T,ARCH,base,digest,sha,save,load

DRIVER=b"""
uint32_t get_x(uint32_t w,uint32_t mode) {
    return mode ? improved(w,mode==2u) : mirror(w);
}
uint32_t hand(uint32_t w,uint32_t mode) {
    uint32_t t=get_x(w,mode);
    return t ? t : eik_exp(w);
}
uint32_t sweep(uint32_t w,const uint32_t *answers,uint32_t *counts) {
    for (uint32_t i=0;i<131072u;i++) {
        for (uint32_t k=0;k<3;k++) {
            uint32_t z=get_x(w+i,k);
            if (z && z!=answers[i]) return w+i;
            counts[2*k+(i>>16)]+=(z!=0u);
        }
    }
    return 0u;
}
"""


def q79():
    p=HERE.parent/"octave-step/check.py"
    assert sha(p)=="a0bbc8ce8e44d6d40f68d0d37a8d6b499228cbb6e0be2013c6417bc23d82b517"
    old=sys.modules["synth"]
    try:
        sys.modules["synth"]=load("octave-step/synth.py")
        spec=util.spec_from_file_location("q79",p)
        h=util.module_from_spec(spec)
        spec.loader.exec_module(h)
    finally:
        sys.modules["synth"]=old
    return h


def run():
    tab,inc,d=expand()
    assert d==json.loads((HERE/"proof.json").read_bytes())
    assert digest(tab)==sha("center.bin") and digest(inc)==sha("center.inc")
    prior=HERE.parent/"embedded-step/full.json"
    assert sha(prior)=="331c280281797607aea6adf83af589c948caede7701518c85a2a7e4d2320f533"
    reference=json.loads(prior.read_bytes())["groups"][:64]
    q=q79()
    h=base().helper("fused-coordinate/test.py")
    assert all(sha(h.KIT/n)==v for n,v in h.REF.items())
    drv=HERE.parent/"octave-step/check.c"
    assert sha(drv)=="2e1da64b71b1e356a91d73e9abd8e4d59e0cee588e28fce599eecb14492df552"
    hist,meta=h.dev()
    grid=set(hist[ARCH[0],0])
    calls=grid.copy()
    source=(HERE/"core.c").read_bytes().replace(b"/* TABLE */",(HERE/"bank.inc").read_bytes())
    source=source.replace(b"table",b"early_table")+b"\n"+(HERE/"lift.c").read_bytes().replace(b"/* TABLE */",inc)
    source+=b"\n#define octave(w) improved((w),1u)\n"+drv.read_bytes()+DRIVER
    rec=[]
    counts=[[],[],[]]
    with TemporaryDirectory(dir=HERE) as tmp:
        path=Path(tmp)
        lib=path/("probe.dll" if os.name=="nt" else "probe.so")
        sp.run(["gcc",*h.FLAGS,"-include",str(h.KIT/"eik.h"),"-x","c","-",str(h.KIT/"template.c"),
                "-o",str(lib)],input=source,cwd=path,check=True,timeout=38,
               env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),tmp))
        dll=ct.CDLL(str(lib))
        try:
            u=ct.c_uint32
            P=ct.POINTER(u)
            for sym,args in (("group",[u,ct.c_int32,u,ct.c_uint64,ct.c_uint64,P,P]),
                             ("sweep",[u,P,P]),("get_x",[u,u]),("hand",[u,u]),("eik_exp",[u])):
                fn=getattr(dll,sym)
                fn.restype=u
                fn.argtypes=args
            answers=(u*(4*T))()
            for i,(start,_,_,digest0) in enumerate(reference):
                w=LO+i*4*T
                st=(u*3)()
                assert int(start,16)==w and dll.group(w,*q.start(w),answers,st)==0
                assert digest(bytes(answers))==digest0
                r=(u*6)()
                assert dll.sweep(w,answers,r)==0 and r[4]+r[5]==st[1]
                for k in range(3):
                    counts[k].extend(r[2*k:2*k+2])
                for a in (w,w+2*T):
                    calls.update(a+j for j in range(0,2*T,881))
                    calls.update(a+j for j in (-1,0,1,T-1,T,T+1,2*T-1,2*T))
            for w in sorted(calls):
                ref=dll.eik_exp(w)
                got=[dll.get_x(w,i) for i in range(3)]
                assert all(dll.hand(w,i)==ref and got[i] in (0,ref) for i in range(3))
                if w in grid:
                    assert all(hist[a,0][w][0]==ref for a in ARCH)
                rec.append([w,w in grid,ref,*got])
        finally:
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(dll._handle)
    raw="".join(json.dumps(r,separators=(",",":"))+"\n" for r in rec).encode()
    (HERE/"host.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    return {"files":{n:sha(n) for n in ("core.c","lift.c","host.py","design.json","proof.json")},
            "source":digest(source),"flags":h.FLAGS,"gcc":sp.check_output(["gcc","--version"]).decode().splitlines()[0],
            "refs":h.REF,"prior":sha(prior),"grid":meta["raw_sha256"],"words_per_mode":M,"counts":counts,
            "hits":list(map(sum,counts)),"mismatch":0,"probes":len(rec),"columns":"w dev ref plain lift factor",
            "fallback":[sum(not r[k] for r in rec) for k in (3,4,5)],"trace":sha("host.jsonl.gz"),"plain":digest(raw)}


if __name__=="__main__":
    d=run()
    save("host.json",d)
    print(d["hits"],d["probes"],d["fallback"])
