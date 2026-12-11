"""Reuse Q79 strata of octave-step, verify bytes against the pinned exact-c census."""
import _ctypes
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import subprocess as sp
from tempfile import TemporaryDirectory
from time import monotonic

from synth import HERE,LO,ARCH,M,tool,build,parent,sha,digest,save

EXTRA=b"""
uint32_t both_modes(uint32_t w,uint32_t mode) { return translate(w,mode); }
uint32_t closed_modes(uint32_t w,uint32_t mode) {
    uint32_t v=translate(w,mode);
    return v ? v : eik_exp(w);
}
uint32_t unit_comparison(uint32_t w) {
    for (uint32_t i=0;i<131072;i++)
        if (translate(w+i,0)!=(w<0xc0000000u ? translate(w+i,1) : 0)) return 1u;
    return 0;
}
"""


def run():
    tic=monotonic()
    h=parent().helper("fused-coordinate/test.py")
    hist,meta=h.dev()
    grid=set(hist[ARCH[0],0])
    tab,inc,d=build()
    assert sha("bank.bin")==digest(tab) and sha("bank.inc")==digest(inc)
    assert json.loads((HERE/"design.json").read_bytes())==d
    assert all(sha(h.KIT/n)==z for n,z in h.REF.items())
    q79=tool("octave-step/check.py")
    refs=HERE.parent/"embedded-step/full.json"
    driver=HERE.parent/"octave-step/check.c"
    assert sha(refs)=="331c280281797607aea6adf83af589c948caede7701518c85a2a7e4d2320f533"
    assert sha(driver)=="2e1da64b71b1e356a91d73e9abd8e4d59e0cee588e28fce599eecb14492df552"
    prior=json.loads(refs.read_bytes())["groups"]
    body=(HERE/"core.c").read_bytes().replace(b"/* TABLE */",inc)
    src=body+b"\n#define octave(w) translate((w),1u)\n"+driver.read_bytes()+EXTRA
    calls=set(grid)
    rows=[]
    groups=[]
    with TemporaryDirectory(dir=HERE) as tmp:
        p=Path(tmp)
        lib=p/("verify.dll" if os.name=="nt" else "verify.so")
        sp.run(["gcc",*h.FLAGS,"-include",str(h.KIT/"eik.h"),"-x","c","-",str(h.KIT/"template.c"),
                "-o",str(lib)],input=src,cwd=p,check=True,timeout=38,
               env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),tmp))
        dll=ct.CDLL(str(lib))
        try:
            u=ct.c_uint32
            for sym in ("eik_exp","unit_comparison","both_modes","closed_modes","group"):
                f=getattr(dll,sym)
                f.restype=u
                if sym=="group":
                    f.argtypes=[u,ct.c_int32,u,ct.c_uint64,ct.c_uint64,ct.POINTER(u),ct.POINTER(u)]
                else:
                    f.argtypes=[u,u] if sym.endswith("modes") else [u]
            values=(u*131072)()
            for i,(start,_,_,truth) in enumerate(prior):
                w=LO+(i<<17)
                st=(u*3)()
                assert int(start,16)==w and dll.group(w,*q79.start(w),values,st)==0
                assert digest(bytes(values))==truth and dll.unit_comparison(w)==0
                assert st[0]+st[1]==131072
                groups.append([start,st[0],st[1],truth])
            for row in d["rows"]:
                w=row["start"]
                width=1<<(16-(w>=LO+M))
                calls.update(w+j for j in range(0,width,769))
                calls.update(w+i+j for i in (0,width//2,width) for j in (-1,0,1))
            for w in sorted(calls):
                ref=dll.eik_exp(w)
                v=[dll.both_modes(w,k) for k in (0,1)]
                assert all(dll.closed_modes(w,k)==ref and v[k] in (0,ref) for k in (0,1))
                if w in grid:
                    assert all(hist[a,0][w][0]==ref for a in ARCH)
                rows.append([w,w in grid,ref,*v])
        finally:
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(dll._handle)
    raw="".join(json.dumps(r,separators=(",",":"))+"\n" for r in rows).encode()
    (HERE/"host.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    host={"driver":sha("full.py"),"files":{n:sha(n) for n in ("design.json","core.c","bank.bin","bank.inc")},
          "prior_full":sha(refs),"driver_c":sha(driver),"tu":digest(src),"references":h.REF,
          "gcc":sp.check_output(["gcc","--version"]).decode().splitlines()[0],"flags":h.FLAGS,
          "grid":meta["raw_sha256"],"probes":len(rows),"fallback":[sum(not r[i] for r in rows) for i in (3,4)],
          "trace":sha("host.jsonl.gz"),"plain":digest(raw),"columns":"w dev exact unit both"}
    save("host.json",host)
    return {"driver":sha("full.py"),"host":sha("host.json"),"words":2*M,"mismatch":0,"probes":len(rows),
            "hits_e0_e1":[sum(x[2] for x in groups[i:i+64]) for i in (0,64)],
            "groups":groups,"elapsed":round(monotonic()-tic,3)}


if __name__=="__main__":
    v=run()
    save("full.json",v)
    print(v["probes"],v["hits_e0_e1"],v["elapsed"])
