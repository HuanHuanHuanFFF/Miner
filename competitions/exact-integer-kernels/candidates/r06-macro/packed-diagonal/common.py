"""Read-only bindings for the pinned exact-c and two local backends."""
import importlib.util
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
FWD = HERE.parent/"shared-forward/forward.py"
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("packed_diagonal_frozen", FWD)
t = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)
SHA = t.sha

MASK = (1<<32)-1
N = 1<<15
WARP_BITS = 14
BASES = (0xc0680000,0xc0800000)
B = 1<<17


def hx(n):
    return f"{n:08x}"


def pinned():
    for n in ("eik.h","template.c"):
        assert SHA((t.RUNTIME/n).read_bytes())==t.HASH[n]


def decoder():
    p = t.TRACE.read_text(encoding="utf-8")
    repl = (
        ("r[1], r[2], r[10] = STOP, STACK, word",
         "r[1], r[2], r[10], r[11], r[12] = STOP, STACK, *word"),
        ("r[0], r[13], r[14] = word, STACK, STOP | 1",
         "r[0], r[1], r[2], r[13], r[14] = *word, STACK, STOP | 1"),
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
    for a,b in repl:
        assert p.count(a)==1,a
        p=p.replace(a,b)
    m=types.ModuleType("packed_diagonal_isa")
    exec(compile(p,str(t.TRACE),"exec"),m.__dict__)
    m.llvm.initialize_all_targets()
    m.llvm.initialize_all_asmprinters()
    return m
