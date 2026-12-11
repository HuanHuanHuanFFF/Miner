"""Local bindings only; no read of scoring data or writes to predecessor routes."""
from pathlib import Path
import importlib.util
import os
import subprocess as sp
import sys
import types

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
HELPER = HERE.parent / "shared-forward/forward.py"
spec = importlib.util.spec_from_file_location("frozen_forward_helper", HELPER)
t = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)
SHA = t.sha
ARCH = t.ARCH
SIGN = 1 << 31
M = 1 << 32
N = 1 << 15
K = 21
Q = 1 << K
S = 1 << 15
HI_A = 6
E_UNIT = 1 << 14
LO, HI = 0x3e800000, 0x40000000  # z in [.25,2)
SIG_OFF = 1 << 23  # |sigmoid input| = 2*z
ROWS = (HI-LO)//N
FN = ("sigmoid", "tanh")
LANES = (("sigmoid", 0), ("sigmoid", SIGN), ("tanh", 0), ("tanh", SIGN))


def hx(w):
    return f"{w:08x}"


def checks():
    for f in ("eik.h", "template.c"):
        assert SHA((t.RUNTIME/f).read_bytes()) == t.HASH[f]


def cc(work, flags, sources, out, extra=()):
    sp.run([os.environ.get("CC", "gcc"), *flags, *extra, *map(str, sources), "-o", str(out)],
           check=True, cwd=work, env={**os.environ, **dict.fromkeys(("TMP", "TEMP", "TMPDIR"), str(work))})


def isa():
    src = t.TRACE.read_text(encoding="utf-8")
    at = "        elif h & 0xf800 == 0x4800:"
    op = """        elif h & 0xff00 == 0xb200:
            k=h>>6&3
            b=(16,8,16,8)[k]
            u=r[rs]&((1<<b)-1)
            r[rd]=(signed(u,b)&MASK) if k<2 else u
        elif h & 0xf000 == 0xc000:
            base_reg=(h>>8)&7
            addr=r[base_reg]
            regs=[j for j in range(8) if h&(1<<j)]
            assert h&0x800 and regs
            for j,i in enumerate(regs):
                r[i]=mem.read(addr+4*j,4)
            if base_reg not in regs:
                r[base_reg]=(addr+4*len(regs))&MASK
"""
    assert src.count(at)==1
    decoder = types.ModuleType("mrl_isa")
    exec(compile(src.replace(at,op+at),str(t.TRACE),"exec"),decoder.__dict__)
    decoder.llvm.initialize_all_targets()
    decoder.llvm.initialize_all_asmprinters()
    return decoder
