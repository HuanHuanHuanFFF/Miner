"""Full exact-c differential for exp on [-4,-1] in magnitude-word half-open convention."""
import _ctypes
import ctypes as ct
import json
import os
from pathlib import Path
import subprocess as sp
from tempfile import TemporaryDirectory
from time import monotonic

from synth import HERE,LO,parent,digest,sha,save

DRIVER=b"""
/* A 131072-word group corresponds to one unsigned-mantissa developer stratum. */
uint32_t group(uint32_t w,uint32_t *answers,uint32_t *counts) {
    for (uint32_t i=0;i<131072u;i++) {
        uint32_t y=eik_exp(w+i), hit=step(w+i,1);
        if ((hit && hit!=y) || close_exp(w+i,1)!=y) return w+i;
        if (w<0xc0000000u && (step(w+i,0)!=hit || close_exp(w+i,0)!=y)) return w+i;
        answers[i]=y;
        counts[hit!=0u]++;
    }
    return 0u;
}
"""


def run():
    start=monotonic()
    h=parent().helper("fused-coordinate/test.py")
    d=json.loads((HERE/"host.json").read_bytes())
    src=(HERE/"core.c").read_bytes().replace(b"/* TABLE */",(HERE/"bank.inc").read_bytes())
    src+=b"\n"+(HERE/"test.c").read_bytes()
    assert digest(src)==d["tu"] and h.FLAGS==d["flags"]
    assert h.REF==d["references"] and all(sha(h.KIT/n)==z for n,z in h.REF.items())
    with TemporaryDirectory(dir=HERE) as tmp:
        path=Path(tmp)
        dll=path/("test.dll" if os.name=="nt" else "test.so")
        sp.run(["gcc",*h.FLAGS,"-include",str(h.KIT/"eik.h"),"-x","c","-",str(h.KIT/"template.c"),
                "-o",str(dll)],input=src+DRIVER,cwd=path,check=True,timeout=40,
               env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),tmp))
        lib=ct.CDLL(str(dll))
        try:
            u=ct.c_uint32
            lib.group.restype=u
            lib.group.argtypes=[u,ct.POINTER(u),ct.POINTER(u)]
            answers=(u*131072)()
            groups=[]
            for j in range(128):
                w=LO+(j<<17)
                counts=(u*2)()
                bad=lib.group(w,answers,counts)
                assert not bad and sum(counts)==131072,(hex(w),hex(bad))
                groups.append([f"{w:08x}",*counts,digest(bytes(answers))])
        finally:
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(lib._handle)
    hit=[sum(r[2] for r in groups[i:i+64]) for i in (0,64)]
    assert hit==d["hits_e0_e1"]
    return {"driver":sha("full.py"),"host":sha("host.json"),"compiled":digest(src+DRIVER),
            "words":1<<24,"hits_e0_e1":hit,"mismatch":0,"elapsed":round(monotonic()-start,3),
            "order":"base, declined, hit, SHA-256 of little-endian 131072 exact-c outputs","groups":groups}


if __name__=="__main__":
    doc=run()
    save("full.json",doc)
    print(doc["words"],doc["hits_e0_e1"],doc["elapsed"])
