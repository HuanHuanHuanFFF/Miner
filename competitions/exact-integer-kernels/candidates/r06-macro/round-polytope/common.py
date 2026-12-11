"""Local evidence helpers; import read-only prior toolchain bindings."""
from pathlib import Path
import ctypes as ct
import hashlib
import importlib.util
import os
import subprocess as sp
import sys

HERE=Path(__file__).resolve().parent
PREV=HERE.parent/"shared-forward/forward.py"
sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location("rp_tools",PREV)
tools=importlib.util.module_from_spec(spec)
spec.loader.exec_module(tools)
LANES=("sigmoid+","sigmoid-","tanhmag","exp+","exp-")
SHA=lambda b:hashlib.sha256(b).hexdigest()
W=1<<23
UINT=ct.c_uint32
PTR=ct.POINTER(UINT)
DPTR=ct.POINTER(ct.c_double)


def oracle(work):
    for f in ("eik.h","template.c"):
        assert SHA((tools.RUNTIME/f).read_bytes())==tools.HASH[f]
    dll=work/("oracle.dll" if os.name=="nt" else "oracle.so")
    sp.run([os.environ.get("CC","gcc"),"-std=c11","-O3","-shared",
            *(["-static-libgcc"] if os.name=="nt" else ["-fPIC"]),
            "-include",str(tools.RUNTIME/"eik.h"),str(tools.RUNTIME/"template.c"),
            str(HERE/"oracle.c"),"-lm","-o",str(dll)],check=True,cwd=work,
           env={**os.environ,**dict.fromkeys(("TMP","TEMP","TMPDIR"),str(work))})
    lib=ct.CDLL(str(dll))
    lib.rp_dense.argtypes=[UINT]*3+[PTR]; lib.rp_dense.restype=None
    lib.rp_subset.argtypes=[UINT]*3+[PTR,PTR]; lib.rp_subset.restype=None
    lib.rp_phases.argtypes=[UINT,ct.c_int,UINT,DPTR,PTR]; lib.rp_phases.restype=None
    return lib


def dense(lib,lane,base,n):
    r=(UINT*n)()
    lib.rp_dense(lane,base,n,r)
    return list(r)


def cohort_base(e):
    return (e+127)<<23
