"""Check the actual integer selector transitions without changing frozen probes."""

import ctypes as ct
from fractions import Fraction as F
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from check import KIT, ROOT, SIGN, fp, helpers, native_domain
from design import HERE, INV, LOG, Q, save, sha


def transition():
    # x16 is the biased integer selector's operand. The first X for which
    # n >= k is derived with an exact ceiling. X/2^16 is a natural float.
    for k in range(1,13):
        x = ((k<<28)-(1<<27)+INV-1)//INV
        h=x.bit_length()-1
        w=((h-16+127)<<23)+(x<<(23-h))-(1<<23)
        assert fp(w)==F(x,1<<16)
        assert fp(w-1)<F(x,1<<16)
        yield k,w


def rational_cell(w, out):
    x=fp(w&(SIGN-1))/16
    t=s=F(1)
    for k in range(1,29):
        t*=x/k
        s+=t
    h=s+t*x/29/(1-x/30)
    l,h=s**16,h**16
    if w&SIGN:
        l,h=1/h,1/l
    y=fp(out)
    assert (fp(out-1)+y)/2 < l <= h < (y+fp(out+1))/2


def main():
    fixed=(HERE/"check.json").read_bytes()
    original=json.loads(fixed)
    probe,ir=HERE/"probe.c",HERE/"probe.ll"
    emit=json.loads((HERE/"emit.json").read_bytes())
    assert sha(probe.read_bytes())==emit["c_sha256"] and sha(ir.read_bytes())==emit["ir_sha256"]
    assert original["emit_sha256"]==sha((HERE/"emit.json").read_bytes())
    hh=helpers()
    hh.checks()
    cc=os.environ.get("CC","gcc")
    flags=original["host"]["flags"]
    assert flags[-2]=="-include" and flags[-1].replace("\\","/").endswith("/eik.h")
    flags=[*flags[:-1],str(KIT/"eik.h")]
    states={}
    with TemporaryDirectory(prefix="eik-jump-audit-",dir=ROOT/".runtime") as td:
        d=Path(td)
        dll=d/("both.dll" if os.name=="nt" else "both.so")
        env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),str(d))
        for tag,src in (("probe",probe),("reference",KIT/"template.c")):
            w=["-Wall","-Wextra","-Werror","-pedantic-errors"] if tag=="probe" else []
            subprocess.run([cc,*flags,*w,"-fPIC","-c",str(src),"-o",tag+".o"],
                           check=True,cwd=d,env=env,timeout=30)
        subprocess.run([cc,"-shared",*(["-static-libgcc"] if os.name=="nt" else []),
                        "probe.o","reference.o","-o",str(dll)],check=True,cwd=d,env=env,timeout=30)
        lib=ct.CDLL(str(dll))
        try:
            f,r,e=[hh.t.unary(lib,p) for p in ("sq3_exp","sq3_phase","eik_exp")]
            for k,p in transition():
                for s in (0,SIGN):
                    for offset in range(-3,4):
                        w=(p+offset)|s
                        assert w not in states and native_domain(w)
                        x=fp(w&(SIGN-1))
                        X=(x*(1<<16)).numerator//(x*(1<<16)).denominator
                        n=((X*INV)+(1<<27))//(1<<28)
                        assert n==k-int(offset<0)
                        z=x*Q-n*LOG
                        assert z.denominator==1 and r(w)==((-1 if s else 1)*int(z))% (1<<32)
                        got,ref=f(w),e(w)
                        assert not got or got==ref
                        rational_cell(w,ref)
                        states[w]={"transition":k,"offset":offset,"reference_exact_c_and_rational":f"{ref:08x}",
                                   "returned_word_or_decline":f"{got:08x}","target_instructions":{}}
        finally:
            hh.t.release(lib)
    isa=hh.isa()
    for a,(_,_,_,emu) in hh.t.ARCH.items():
        elf,asm=hh.t.target_obj(isa,ir.read_text(encoding="ascii"),a)
        prev=original["target"]["targets"][a]
        assert sha(elf)==prev["elf_sha256"] and sha(asm.encode("ascii"))==prev["asm_sha256"]
        pc,mem,_,_=isa.image(elf,"sq3_exp")
        for w,st in states.items():
            v,n=getattr(isa,emu)(pc,mem,w)
            assert f"{v:08x}"==st["returned_word_or_decline"]
            st["target_instructions"][a]=n
    ok=sum(int(r["returned_word_or_decline"],16)!=0 for r in states.values())
    assert len(states)==168 and ok==141
    ans={"scope":"12 actual selector transitions, +/-3 adjacent words for each sign; original probe and re-emitted ELF unchanged",
         "original_check_sha256":sha(fixed),"driver_sha256":sha(Path(__file__).read_bytes()),
         "probe_sha256":emit["c_sha256"],"exact_c_sha256":sha((KIT/"template.c").read_bytes()),
         "tested":len(states),"certified":ok,"declined":len(states)-ok,"target_replays":2*len(states),
         "integer_selection_transitions":[[n,f"{w:08x}"] for n,w in transition()],
         "words":{f"{w:08x}":st for w,st in states.items()}}
    save("jump-audit.json",ans)
    print("PASS",ans["tested"],ans["certified"],ans["declined"],ans["target_replays"],
          ans["integer_selection_transitions"][0])


if __name__=="__main__":
    main()
