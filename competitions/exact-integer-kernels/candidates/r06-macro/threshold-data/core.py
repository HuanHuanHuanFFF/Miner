"""Moving thresholds: typed integer output probe and natural-word endpoint checks."""
import ctypes as ct
from collections import defaultdict
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
KIT=ROOT/".runtime/eik-r01"
REF=KIT/"template.c"
HEADER=KIT/"eik.h"
sys.path.insert(0,str(HERE.parent/"dispatch-code"))
from test import get_grid, tracer, ZS, BASE, TS

FN=("exp","sigmoid","tanh")
BOUNDS=dict(exp=(-25,7,16),sigmoid=(-24,7,16),tanh=(-12,4,14))
SIGN=1<<31
MASK=(1<<32)-1
R=1<<16
P=32
OUT=0x7fffffff


def shape(f):
    e,h,k=BOUNDS[f]
    return (127+e)*128,(h-e)*128+30,k


def project(f,w):
    lo,n,k=shape(f)
    t=((w>>16)&32767)+(w&31)-lo
    q=t*(n-t)
    assert -SIGN<=q<SIGN
    return t,q,((q>>k)&63)|((w>>25)&64)


def exterior(f,w,t):
    if t<0:
        return {"exp":0x3f800000,"sigmoid":0x3f000000,"tanh":w}[f]
    if w&(SIGN-1)>0x7f800000:
        return w|0x400000
    if f=="tanh":
        return 0x3f800000|(w&SIGN)
    return 0 if w&SIGN else (0x3f800000 if f=="sigmoid" else 0x7f800000)


def sha(x):
    return sha256(x).hexdigest()


def dump(name,data):
    (HERE/name).write_bytes((json.dumps(data,indent=2)+"\n").encode("ascii"))


def packed(name,rows):
    blob=gzip.compress(b"".join((json.dumps(row,separators=(",",":"))+"\n").encode("ascii") for row in rows),mtime=0)
    (HERE/name).write_bytes(blob)
    return sha(blob)


def unpacked(name,digest):
    blob=(HERE/name).read_bytes()
    assert sha(blob)==digest
    return [json.loads(x) for x in gzip.decompress(blob).splitlines()]


def emit(banks):
    c=["/* Uncertified hot output. Outside the two moving roots the return is final. */",
       "typedef struct { uint32_t A,B,C,H; } Cell;"]
    for f,rows in banks.items():
        lo,n,k=shape(f)
        c.append(f"static const Cell table_{f}[128] = {{")
        c.extend("    {"+", ".join(f"0x{x:08x}u" for x in row)+"}," for row in rows)
        c.append("};")
        tiny,large={"exp":("0x3f800000u","(w>>31) ? 0u : 0x7f800000u"),
                    "sigmoid":("0x3f000000u","(w>>31) ? 0u : 0x3f800000u"),
                    "tanh":("w","(w & 0x80000000u) | 0x3f800000u")}[f]
        c.append(f"""
uint32_t try_{f}(uint32_t w)
{{
    uint32_t t = ((w << 1) >> 17) + (w & 31u) - {lo}u;
    uint32_t q = t * ({n}u - t);
    if (q >> 31) {{
        if (t >> 31) return {tiny};
        if ((w << 1) > 0xff000000u) return w | 0x400000u;
        return {large};
    }}
    uint32_t j = ((q >> {k}) & 63u) | ((w >> 25) & 64u);
    Cell r = table_{f}[j];
    uint32_t p = r.A*w + r.B + r.C*q;
    return r.H + (p >> 6);
}}
""")
    return "\n".join(c).encode("ascii")


def calibration(ref,f):
    """One three-point centre stencil per occupied slot, never fitted to the grid."""
    lo,n,k=shape(f)
    best={}
    for s in range(2):
        for a in range(lo-15,lo+n-14):
            w=(s<<31)+(a<<16)+32768+15
            t,q,j=project(f,w)
            # Prefer a central binade when the folded address is ambiguous.
            key=(abs(a-127*128-64),abs(((q>>(k-1))&1)-1),a)
            if j not in best or key<best[j][0]:
                best[j]=(key,w)
    bank=[]; samples=[]
    for j in range(128):
        if j not in best:
            bank.append([0,0,0,0])
            continue
        w=best[j][1]
        m,y,p=[ref(w+i*R) for i in (-1,0,1)]
        t,q,idx=project(f,w)
        assert idx==j
        # q(t+1)-2q(t)+q(t-1)=-2; solve the Q6 secant, nearest integer A.
        C=-32*(p-2*y+m)
        A=(32*(p-m)-C*(n-2*t)+R//2)//R
        H=y-(1<<25)
        B=(1<<31)+32-A*w-C*q
        row=[v&MASK for v in (A,B,C,H)]
        assert ((row[3]+(((A*w+B+C*q)&MASK)>>6))&MASK)==y
        bank.append(row)
        samples.append([f,j,w,m,y,p])
    return bank,samples


def initial_words(lanes):
    grid={f:{w for w,_ in lanes[TS[0],f]} for f in FN}
    for f in FN:
        lo,n,_=shape(f)
        for sg in (0,SIGN):
            for rho in range(P):
                for base in (lo-rho,lo+n-rho):
                    for step in (-1,0,1):
                        grid[f].add(sg+((base+step)<<16)+rho)
            for raw in (0,1,0x007fffff,0x7f800000,0x7f800001,0x7fc12345,SIGN-1):
                grid[f].add(sg+raw)
    return grid


def run():
    assert sha(REF.read_bytes())=="3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"
    assert sha(HEADER.read_bytes())=="a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
    lanes,_=get_grid()
    grid=initial_words(lanes)
    flags=["-std=c11","-O2","-ffreestanding","-fno-builtin","-Werror","-fsanitize=undefined",
           "-fsanitize-undefined-trap-on-error","-static-libgcc","-shared","-include",str(HEADER)]
    tables={}; endpoints=[]; anchors=[]; probes=[]
    with tempfile.TemporaryDirectory(dir=HERE,prefix="local-") as td:
        env=dict(os.environ,TEMP=td,TMP=td,TMPDIR=td)
        cc=os.environ.get("CC","gcc")
        def compile_one(src):
            dll=Path(td)/(src.stem+(".dll" if os.name=="nt" else ".so"))
            subprocess.run([cc,*flags,str(src),"-o",str(dll)],check=True,cwd=td,env=env,timeout=22)
            return ct.CDLL(str(dll))
        def fun(dll,sym):
            fn=getattr(dll,sym)
            fn.argtypes,fn.restype=[ct.c_uint32],ct.c_uint32
            return fn
        lib=compile_one(REF)
        for f in FN:
            ref=fun(lib,"eik_"+f)
            tables[f],items=calibration(ref,f)
            anchors.extend(items)
            for _,_,w,*_ in items:
                grid[f].add(w)
            for sg in (0,SIGN):
                for a in range(122*128,131*128):
                    w=sg+(a<<16)
                    endpoints.append([f,w,ref(w),ref(w+R-1)])
        c=emit(tables)
        (HERE/"trial.c").write_bytes(c)
        exe=compile_one(HERE/"trial.c")
        try:
            counts={}
            for f in FN:
                ref=fun(lib,"eik_"+f)
                trial=fun(exe,"try_"+f)
                active=correct=0
                for w in sorted(grid[f]):
                    t,q,j=project(f,w)
                    observed=trial(w); truth=ref(w)
                    if q<0:
                        assert observed==truth==exterior(f,w,t)
                        kind="tiny" if t<0 else ("nan" if w&(SIGN-1)>0x7f800000 else "large")
                    else:
                        A,B,C,H=tables[f][j]
                        assert observed==(H+(((A*w+B+C*q)&MASK)>>6))&MASK
                        active+=1
                        correct+=observed==truth
                        kind="trial"
                    probes.append([f,w,truth,observed,kind])
                counts[f]={"n":len(grid[f]),"active":active,"active_correct_without_guard":correct}
        finally:
            if os.name=="nt":
                from _ctypes import FreeLibrary
                FreeLibrary(exe._handle); FreeLibrary(lib._handle)
    dump("cells.json",tables)
    result={"source_sha256":sha(c),"exact_c":sha(REF.read_bytes()),"header":sha(HEADER.read_bytes()),
            "zip":ZS,"base":BASE,"endpoints":len(endpoints)*2,"anchors":len(anchors),
            "natural_sha256":packed("natural.jsonl.gz",endpoints),"anchors_sha256":packed("anchors.jsonl.gz",anchors),
            "host_sha256":packed("host.jsonl.gz",probes),"probes":counts,"bounds":BOUNDS}
    dump("host.json",result)
    print(counts)


if __name__=="__main__":
    run()
