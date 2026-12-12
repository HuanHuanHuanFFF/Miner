"""Negative four-binade census and exact reference tests of translation and high-word control."""
import _ctypes
import ctypes as ct
from fractions import Fraction as F
import gzip
from importlib import util
import json
import os
from pathlib import Path
import subprocess as sp
import sys
from tempfile import TemporaryDirectory
from time import monotonic

from synth import HERE,LO,T,Q,M,S,ARCH,sha,digest,save,make,base

CONTROL=HERE.parent/"phase-span"
DRIVER=b"""
uint32_t probe(uint32_t w) { return axis(w); }
uint32_t closed(uint32_t w) {
    uint32_t y=axis(w);
    return y ? y : eik_exp(w);
}
uint32_t compare(uint32_t w,const uint32_t *truth,uint32_t *counts) {
    for (uint32_t j=0;j<131072;j++) {
        uint32_t a=axis(w+j);
        uint32_t b=span(w+j,0,0);
        if (b!=span(w+j,0,1) || (b>1 && b!=truth[j])) return 1;
        counts[2*(a!=0)+(b>1)]++;
    }
    return 0;
}
"""


def setup():
    manifest=CONTROL/"SHA256SUMS"
    assert sha(manifest)=="52978b28d707d3549eb67fb9e396e33752048907ab46bd5814976f5a1c58be02"
    for v in manifest.read_text().splitlines():
        z,n=v.split(maxsplit=1)
        assert sha(CONTROL/n)==z
    old=sys.modules["synth"]
    try:
        for name,pin in (("synth","de22da15244d6ec240dca96eaa9f7164286e0845ff03354a67bcfe81ab1735ca"),
                         ("check","a0bbc8ce8e44d6d40f68d0d37a8d6b499228cbb6e0be2013c6417bc23d82b517")):
            p=HERE.parent/"octave-step"/(name+".py")
            assert sha(p)==pin
            s=util.spec_from_file_location(name,p)
            tool=util.module_from_spec(s)
            if name=="synth":
                sys.modules[name]=tool
            s.loader.exec_module(tool)
    finally:
        sys.modules["synth"]=old
    return tool


def interval(w,tool):
    dx=F(2)**((w>>23&255)-127)/M
    one=1<<79
    # Every output here has unbiased exponent -1 before rounding.
    lo,hi=tool.fx(-dx*(M+w%M))
    x,y=tool.fx(-dx)
    assert F(1,2)<lo<hi<1 and 0<x<y<1
    a=int(lo*2*one)
    b=int((1-x)*one)
    assert a==int(hi*2*one) and b==int((1-y)*one)
    return -1,a>>64,a%(1<<64),b


def run():
    tic=monotonic()
    q79=setup()
    helper=base().parent().helper("fused-coordinate/test.py")
    hist,meta=helper.dev()
    assert all(sha(helper.KIT/n)==v for n,v in helper.REF.items())
    tab,inc,proof=make()
    assert proof==json.loads((HERE/"design.json").read_bytes()) and proof["tally"]=={"live":256}
    assert sha("bank.inc")==digest(inc) and sha("bank.bin")==digest(tab)
    old=CONTROL/"carry"
    compare=json.loads((old/"host.json").read_bytes())
    control=(old/"core.c").read_bytes()
    table=(old/"bank.bin").read_bytes()
    import struct
    rows=list(struct.iter_unpack("<II",table))
    text=("static const struct pair bank[] = {"+",".join("{%du,%du}"%x for x in rows)+"};").encode()
    control=control.replace(b"/* TABLE */",text).replace(b"bank",b"phase_bank")
    driver=HERE.parent/"octave-step/check.c"
    assert sha(driver)=="2e1da64b71b1e356a91d73e9abd8e4d59e0cee588e28fce599eecb14492df552"
    src=(HERE/"core.c").read_bytes().replace(b"/* TABLE */",inc)
    src+=b"\n"+control+b"\n#define octave(w) axis(w)\n"+driver.read_bytes().split(b"uint32_t probe(")[0]+DRIVER
    grid=set(hist[ARCH[0],0])
    calls=grid.copy()
    groups=[]
    records=[]
    with TemporaryDirectory(dir=HERE) as tmp:
        path=Path(tmp)
        lib=path/("check.dll" if os.name=="nt" else "check.so")
        sp.run(["gcc",*helper.FLAGS,"-include",str(helper.KIT/"eik.h"),"-x","c","-",str(helper.KIT/"template.c"),
                "-o",str(lib)],input=src,cwd=path,check=True,timeout=36,
               env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),tmp))
        dll=ct.CDLL(str(lib))
        try:
            u=ct.c_uint32
            P=ct.POINTER(u)
            for sym,args in (("group",[u,ct.c_int32,u,ct.c_uint64,ct.c_uint64,P,P]),("compare",[u,P,P]),
                             ("probe",[u]),("closed",[u]),("eik_exp",[u]),("span",[u,u,u])):
                fn=getattr(dll,sym)
                fn.restype=u
                fn.argtypes=args
            values=(u*(2*T))()
            for i in range(256):
                w=LO+i*2*T
                st,r=(u*3)(),(u*4)()
                assert dll.group(w,*interval(w,q79),values,st)==0
                assert dll.compare(w,values,r)==0
                assert sum(r)==2*T and r[2]+r[3]==st[1]
                assert r[1]+r[3]==compare["hits_per_stratum"]["exp"][i]
                groups.append([w,*r,digest(bytes(values))])
                for d in (0,T,2*T-1):
                    assert values[d]==dll.eik_exp(w+d)
                calls.update(w+j for j in range(0,2*T,1171))
                calls.update(w+j for j in (-1,0,1,T-1,T,T+1,2*T-1,2*T))
            for w in sorted(calls):
                ref=dll.eik_exp(w)
                x,y=dll.probe(w),dll.span(w,0,0)
                assert x in (0,ref) and y in (0,1,ref) and dll.closed(w)==ref
                if w in grid:
                    assert all(hist[a,0][w][0]==ref for a in ARCH)
                records.append([w,w in grid,ref,x,y])
        finally:
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(dll._handle)
    raw="".join(json.dumps(r,separators=(",",":"))+"\n" for r in records).encode()
    (HERE/"host.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    totals=[list(map(sum,zip(*(g[1:5] for g in groups[i:i+64])))) for i in range(0,256,64)]
    return {"driver":sha("host.py"),"core":sha("core.c"),"design":sha("design.json"),
            "prior":sha(CONTROL/"SHA256SUMS"),"oracle":sha(driver),"source":digest(src),"flags":helper.FLAGS,
            "references":helper.REF,"history":meta["raw_sha256"],"gcc":sp.check_output(["gcc","--version"]).decode().splitlines()[0],
            "columns":"w dev exact axis span","trace":sha("host.jsonl.gz"),"plain":digest(raw),
            "grid":len(grid),"probes":len(records),"true_fallback":sum(not x[3] for x in records),
            "census":4*M,"wrong":0,"group_order":"start neither span_only axis_only both true_u32le_sha256",
            "totals":totals,"elapsed":round(monotonic()-tic,3),"groups":groups}


if __name__=="__main__":
    d=run()
    save("host.json",d)
    print(d["totals"],d["probes"],d["elapsed"])
