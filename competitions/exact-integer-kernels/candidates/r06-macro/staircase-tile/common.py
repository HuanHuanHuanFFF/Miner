"""Read-only reuse of pinned exact-c and target build helpers."""
import ctypes as ct
import importlib.util
import os
from pathlib import Path
import subprocess as sp
import sys

HERE=Path(__file__).resolve().parent
PREV=HERE.parent/"round-polytope"
sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location("rp_pinned_helper",PREV/"common.py")
rp=importlib.util.module_from_spec(spec)
spec.loader.exec_module(rp)
t=rp.tools
SHA=rp.SHA
LANES=rp.LANES
U=ct.c_uint32
I=ct.c_int64
UP=ct.POINTER(U)
IP=ct.POINTER(I)


def hull(work):
    cc=os.environ.get("CC","gcc")
    dll=work/("hull.dll" if os.name=="nt" else "hull.so")
    sp.run([cc,"-std=c11","-O2","-Wall","-Wextra","-Werror","-shared",
            *(["-static-libgcc"] if os.name=="nt" else ["-fPIC"]),
            str(HERE/"hull.c"),"-o",str(dll)],check=True,cwd=work,
           env={**os.environ,**dict.fromkeys(("TMP","TEMP","TMPDIR"),str(work))})
    lib=ct.CDLL(str(dll))
    lib.staircase_box.argtypes=[U,UP,U,U,U,IP]
    lib.staircase_box.restype=ct.c_int
    lib.given_box.argtypes=[U,IP,IP,IP]
    lib.given_box.restype=ct.c_int
    return lib


def hx(x): return f"{x:08x}"


def oriented(ref,lane):
    pol=-1 if lane in (1,4) else 1
    vals=[pol*(x-ref[0]) for x in ref]
    assert sorted(vals)==vals
    return vals
