"""Fixed local helpers; do not write any predecessor artifact."""
import importlib.util
import os
from pathlib import Path
import subprocess as sp
import sys
import types

HERE = Path(__file__).resolve().parent
FWD = HERE.parent/"shared-forward/forward.py"
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("frozen_anchor_helpers",FWD)
t = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)
SHA = t.sha

SIGN = 1<<31
M = 1<<32
LO, HI = 0x3d000000, 0x41000000
Q = 1<<31
B = 1024
JBITS = 10
STEP = 1<<18
E = 1<<14
PLO = (127-12)*B
PHI = (127+12)*B
LN = 1488522236
UFILES = ("probe.c","log-table.c")


def hx(w):
    return f"{w:08x}"


def in_domain(w):
    return LO <= (w&(SIGN-1)) < HI


def key(w):
    return (M-1)^w if w&SIGN else w|SIGN


def raw(k):
    return k^SIGN if k&SIGN else (M-1)^k


def pinned():
    for n in ("eik.h","template.c"):
        assert SHA((t.RUNTIME/n).read_bytes())==t.HASH[n]


def build(work, exact=False):
    import ctypes as ct
    cc = os.environ.get("CC","gcc")
    env = {**os.environ,**dict.fromkeys(("TMP","TEMP","TMPDIR"),str(work))}
    p = work/("anchor.dll" if os.name=="nt" else "anchor.so")
    common = [cc,"-std=c11","-O2","-ffreestanding","-fno-builtin",
              *(["-fPIC"] if os.name!="nt" else [])]
    sources = [HERE/n for n in UFILES]
    if exact:
        pinned()
        o = work/"fixed-exact.o"
        sp.run([*common,"-include",str(t.RUNTIME/"eik.h"),"-c",str(t.RUNTIME/"template.c"),
                "-o",str(o)],cwd=work,check=True,env=env)
        sources += [HERE/"unguarded.c",HERE/"verify.c",o]
    sp.run([*common,"-Wall","-Wextra","-Werror","-pedantic-errors","-fsanitize=undefined",
            "-fsanitize-undefined-trap-on-error","-shared",
            *(["-static-libgcc"] if os.name=="nt" else []),*map(str,sources),"-o",str(p)],
           cwd=work,check=True,env=env)
    return ct.CDLL(str(p))


def isa():
    src = t.TRACE.read_text(encoding="utf-8")
    for a,b in (
        ("r[1], r[2], r[10] = STOP, STACK, word",
         "r[1], r[2], r[10], r[11] = STOP, STACK, *word"),
        ("r[0], r[13], r[14] = word, STACK, STOP | 1",
         "r[0], r[1], r[13], r[14] = *word, STACK, STOP | 1"),
    ):
        assert src.count(a)==1
        src = src.replace(a,b)
    mark = "        elif h & 0xf800 == 0x4800:"
    ext = """        elif h & 0xff00 == 0xb200:
            k=h>>6&3
            b=(16,8,16,8)[k]
            u=r[rs]&((1<<b)-1)
            r[rd]=(signed(u,b)&MASK) if k<2 else u
"""
    assert src.count(mark)==1
    mod = types.ModuleType("anchor_trace")
    exec(compile(src.replace(mark,ext+mark),str(t.TRACE),"exec"),mod.__dict__)
    mod.llvm.initialize_all_targets()
    mod.llvm.initialize_all_asmprinters()
    return mod
