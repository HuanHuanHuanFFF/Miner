"""Read-only bindings for exact-c and fixed development accounting."""
import ctypes as ct
import importlib.util
import os
from pathlib import Path
import subprocess as sp
import sys

HERE=Path(__file__).resolve().parent
FWD=HERE.parent/"shared-forward/forward.py"
sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location("native_side_readonly",FWD)
t=importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)
SHA=t.sha
M=1<<23
SIGN=1<<31
LO,HI=0x3d000000,0x41000000  # common z in [2^-5,8)
SPANS=(("T",0x3f400000,1<<18),("D",0x3ff00000,1<<18))
SELECT=("tanh","plus","minus")
U=ct.c_uint32
PTR=ct.POINTER(U)


def hx(w):
    return f"{w:08x}"


def build(work):
    for n in ("eik.h","template.c"):
        assert SHA((t.RUNTIME/n).read_bytes())==t.HASH[n]
    env={**os.environ,**dict.fromkeys(("TMP","TEMP","TMPDIR"),str(work))}
    obj=work/"reference.o"
    dll=work/("data.dll" if os.name=="nt" else "data.so")
    cc=[os.environ.get("CC","gcc"),"-std=c11","-O2","-ffreestanding","-fno-builtin",
        *(["-fPIC"] if os.name!="nt" else [])]
    sp.run([*cc,"-c","-include",str(t.RUNTIME/"eik.h"),str(t.RUNTIME/"template.c"),"-o",str(obj)],
           cwd=work,env=env,check=True)
    sp.run([*cc,"-Wall","-Wextra","-Werror","-pedantic-errors","-fsanitize=undefined",
            "-fsanitize-undefined-trap-on-error","-shared",
            *(["-static-libgcc"] if os.name=="nt" else []),str(HERE/"census.c"),str(obj),"-o",str(dll)],
           cwd=work,env=env,check=True)
    return ct.CDLL(str(dll))
