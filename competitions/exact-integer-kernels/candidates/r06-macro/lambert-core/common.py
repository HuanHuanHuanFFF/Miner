"""Local imports of read-only native/ISA/history helpers."""
import importlib.util
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
FWD = HERE.parent/"shared-forward/forward.py"
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("lambert_frozen_tools",FWD)
t = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)
SHA = t.sha
S = 1<<32
SIGN = 1<<31
LO = {"tanh":0x3c800000,"sigmoid":0x3d000000}
HI = {"tanh":0x40800000,"sigmoid":0x41000000}
FN = ("tanh","sigmoid")


def hx(x):
    return f"{x:08x}"


def mag(w):
    return w&(SIGN-1)


def contains(fn,w,wide=False):
    return LO[fn]<=mag(w)<HI[fn]+((1<<23) if wide else 0)


def isa():
    """Return EABI 2-register result and use RV32's actual unsigned MULHU."""
    s = t.TRACE.read_text(encoding="utf-8")
    ops = (
        ("            return r[10], count","            return (r[10],r[11]), count"),
        ("            return r[0], count","            return (r[0],r[1]), count"),
        ("                assert f == 0\n                w = u * v",
         "                assert f in (0,3)\n                w = u*v if f==0 else (u*v)>>32"),
        ("        elif h & 0xf800 == 0x4800:",
         """        elif h & 0xff00 == 0xb200:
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
        elif h & 0xf800 == 0x4800:"""),
    )
    for a,b in ops:
        assert s.count(a)==1,a
        s=s.replace(a,b)
    m = types.ModuleType("lambert_isa")
    exec(compile(s,str(t.TRACE),"exec"),m.__dict__)
    m.llvm.initialize_all_targets()
    m.llvm.initialize_all_asmprinters()
    return m
