"""Verify C11 against a separate exact-c, and replay both full raw ISA entries."""

from collections import Counter, defaultdict
import ctypes as ct
from fractions import Fraction as F
import gzip
import importlib.util
import json
import math
import os
from pathlib import Path
import platform
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic
from zipfile import ZipFile

from design import HERE, LO, Q, RAD, SPAN, ln2_interval, save, sha

U = ct.c_uint32
SIGN = 1 << 31
ROOT = HERE.parents[4]
KIT = ROOT/".runtime/eik-r01"
ARC = HERE.parents[1]/"r05-resume/measurement/artifact-48755072668.zip"
ARC_SHA = "23fca8599904704734047723a341e658d65b3854d9b1a923ad7e14457e43c1df"
REF = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"


def load(name, file, pin):
    assert sha(file.read_bytes())==pin
    s=importlib.util.spec_from_file_location(name,file)
    m=importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def helpers():
    return load("sq3_isa_tools",HERE.parent/"modular-rank-lift/common.py",
                "532800042611877a4fa3935d750454b5170f639db124972e6a352ec8dab6fd7d")


def old_data():
    assert sha(ARC.read_bytes())==ARC_SHA
    with ZipFile(ARC) as a:
        b=a.read("r05-public-portfolio.jsonl.gz")
        h=json.loads(a.read("r05-public-portfolio.json"))
        frozen=json.loads(a.read("compare.json"))["champions"][REF]
    assert h["source_sha256"]["50"]==REF and h["raw_sha256"]==sha(b)
    lanes=defaultdict(dict)
    for row in gzip.decompress(b).splitlines():
        t,f,w,y,n=json.loads(row)
        lanes[t,f][int(w,16)]=(int(y,16),n["50"])
    for v in lanes.values():
        assert len(v)==6728
    return lanes,h,frozen


def native_domain(w):
    return LO<=w&(SIGN-1)<LO+SPAN


def signed(w):
    return w if not w&SIGN else w-(1<<32)


def fp(w):
    assert 0<(w>>23)<255
    return ((1<<23)+(w&0x7fffff))*F(2)**((w>>23)-150)


def anchored_witness(w, wrong, expected):
    # Certify the exact-c output by independently evaluating exp(x/16)
    # with rational outward bounds, then squaring four times.
    x=fp(w&(SIGN-1))
    t=s=F(1)
    for k in range(1,25):
        t*=x/(16*k)
        s+=t
    top=s+t*x/(16*25)/(1-x/(16*26))
    a,b=s**16,top**16
    if w&SIGN:
        a,b=1/b,1/a
    z=fp(expected)
    lo,hi=(fp(expected-1)+z)/2,(z+fp(expected+1))/2
    assert wrong!=expected and lo<a<=b<hi
    return {"input":f"{w:08x}","unchecked":f"{wrong:08x}",
            "correct_RNE":f"{expected:08x}","correct_round_cell":[str(lo),str(hi)]}


def fixture_words(old):
    all_words=set(old)
    ln=(sum(ln2_interval())/2)
    for n in range(1,24):
        # Find the nearest raw input to n*ln(2)/2; include both the output
        # binade seam and the halfway changes in the integer n selector.
        x=n*ln/2
        l,h=LO,LO+SPAN
        while l<h:
            m=(l+h)//2
            if fp(m)<x:
                l=m+1
            else:
                h=m
        for sign in (0,SIGN):
            all_words.update(w|sign for w in range(l-12,l+13))
    for sign in (0,SIGN):
        all_words.update(w|sign for w in (0,1,0x7fffff,0x800000,0x7f7fffff,
                                          0x7f800000,0x7f800001,0x7fffffff))
        for e in range(9):
            all_words.update((LO+(e<<23)+d)|sign for d in (-1,0,1))
    return sorted(all_words)


def host(helper,old):
    helper.checks()
    cc=os.environ.get("CC","gcc")
    flags=["-std=c11","-O2","-ffreestanding","-fno-builtin","-ftrivial-auto-var-init=zero",
           "-fsanitize=undefined","-fsanitize-undefined-trap-on-error","-include",str(KIT/"eik.h")]
    results, counters, full = {}, Counter(), Counter()
    witness=None
    with TemporaryDirectory(prefix="eik-sq3-",dir=ROOT/".runtime") as td:
        d=Path(td)
        dll=d/("sq3.dll" if os.name=="nt" else "sq3.so")
        env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),str(d))
        for n,p in (("probe",HERE/"probe.c"),("verify",HERE/"verify.c"),("template",KIT/"template.c")):
            strict=["-Wall","-Wextra","-Werror","-pedantic-errors"] if n!="template" else []
            subprocess.run([cc,*flags,*strict,"-fPIC","-c",str(p),"-o",n+".o"],check=True,
                           cwd=d,env=env,timeout=38)
        subprocess.run([cc,"-shared",*(["-static-libgcc"] if os.name=="nt" else []),
                        "probe.o","verify.o","template.o","-o",str(dll)],
                       check=True,cwd=d,env=env,timeout=38)
        lib=ct.CDLL(str(dll))
        try:
            fun={n:helper.t.unary(lib,n) for n in ("sq3_exp","sq3_phase","sq3_value","sq3_reduced",
                                                "sq3_closed","sq3_unchecked","eik_exp")}
            sweep=lib.sq3_sweep
            sweep.argtypes=[U,U,ct.POINTER(U),ct.POINTER(U)]
            sweep.restype=U
            for e in range(8):
                for s in (0,SIGN):
                    for k in (0x0fa000,0x6ce000):
                        n=8192
                        b=(LO+(e<<23)+k)|s
                        c,d0=(U*3)(),(U*3)()
                        bad=sweep(b,n,c,d0)
                        assert not bad and c[0]+c[1]==n
                        for i,x in enumerate(("accepted","declined","unguarded_wrong")):
                            full[x]+=c[i]
                        if witness is None and d0[0]:
                            witness=anchored_witness(*d0)
            for w in fixture_words(old):
                y,ex=fun["sq3_exp"](w),fun["eik_exp"](w)
                r,f=fun["sq3_phase"](w),fun["sq3_value"](w)
                assert (not y or y==ex) and fun["sq3_closed"](w)==ex
                if native_domain(w):
                    assert abs(signed(r))<RAD*Q
                    assert f==fun["sq3_reduced"](r)
                    counters["hit" if y else "rounding_declined"]+=1
                else:
                    assert r==f==y==0
                    counters["outside"]+=1
                results[w]=(y,ex,r,f)
        finally:
            helper.t.release(lib)
    assert witness and full["unguarded_wrong"]>0
    return results,{"fixed_full_natural_tiles":32,"words_per_tile":8192,"full_tiles":dict(full),
                    "grid":dict(counters),"grid_real_exact_c_handoffs":counters["outside"]+counters["rounding_declined"],
                    "reference_sha256":sha((KIT/"template.c").read_bytes()),"header_sha256":sha((KIT/"eik.h").read_bytes()),
                    "verify_c_sha256":sha((HERE/"verify.c").read_bytes()),"native_first_unguarded_wrong":witness,
                    "host_platform":platform.platform(),"host_cpu":platform.processor(),
                    "gcc":subprocess.check_output([cc,"--version"],text=True).splitlines()[0],"flags":flags}


def target(helper,states,old,p):
    assert sha(helper.t.TRACE.read_bytes())=="be1bf1d01bd7e237d477ed48516e8caa291603ba90c35a48792a13e781f71421"
    t=helper.isa()
    ir=(HERE/"probe.ll").read_bytes()
    assert sha(ir)==p["ir_sha256"]
    targets,rows={},[]
    for a,(_,_,_,emu) in helper.t.ARCH.items():
        elf,asm=helper.t.target_obj(t,ir.decode("ascii"),a)
        asm=asm.encode("ascii")
        (HERE/f"probe-{a}.s").write_bytes(asm)
        pc,maps,sz,rl=t.image(elf,"sq3_exp")
        rp,rm,sz2,rl2=t.image(elf,"sq3_reduced")
        assert sz==sz2 and rl==rl2
        call=getattr(t,emu)
        gs=defaultdict(Counter)
        pairs=[]
        for w,(v,ex,r,f) in states.items():
            u,n=call(pc,maps,w)
            assert u==v,(a,hex(w),hex(u),hex(v))
            rn=None
            if native_domain(w):
                nv,rn=call(rp,rm,r)
                assert nv==f,(a,hex(r),hex(nv),hex(f))
                gs["free_reduced_word_to_q31"][rn]+=1
            gs["hit" if v else "rounding_declined" if native_domain(w) else "outside"][n]+=1
            b=old[a,"exp"].get(w)
            if v and b:
                assert b[0]==v==ex
                pairs.append((n,b[1]))
            rows.append([a,f"{w:08x}",f"{v:08x}",n,rn,None if b is None else b[1]])
        targets[a]={"elf_sha256":sha(elf),"asm_sha256":sha(asm),"sections_both_probes":sz,"relocations":rl,
                    "paths":{k:helper.t.slim_hist(v) for k,v in gs.items()},
                    "paired_hits":len(pairs),"paired_faster":sum(n<o for n,o in pairs),
                    "paired_means":([sum(v)/len(v) for v in zip(*pairs)] if pairs else None)}
    raw="".join(json.dumps(i,separators=(",",":"))+"\n" for i in rows).encode("ascii")
    arc=gzip.compress(raw,mtime=0)
    (HERE/"target.jsonl.gz").write_bytes(arc)
    return {"scope":"LLVM O2 companion ELF, counts from raw exp to RNE or decline, no target fallback; reduced Q31 leaf separately",
            "llvm":t.llvm.llvm_version_info,"raw_exp_replays":len(rows),
            "reduced_Q31_additional_replays":sum(r[4] is not None for r in rows),
            "gzip_sha256":sha(arc),"raw_sha256":sha(raw),"targets":targets}


def main():
    start=monotonic()
    p=json.loads((HERE/"emit.json").read_bytes())
    assert p["c_sha256"]==sha((HERE/"probe.c").read_bytes())
    assert p["design_sha256"]==sha((HERE/"design.json").read_bytes())
    hh=helpers()
    old,_,_=old_data()
    assert old["rv32im","exp"].keys()==old["thumbv6m","exp"].keys()
    s,h=host(hh,old["rv32im","exp"])
    t=target(hh,s,old,p)
    save("check.json",{"emit_sha256":sha((HERE/"emit.json").read_bytes()),
                      "driver_sha256":sha(Path(__file__).read_bytes()),"host":h,"target":t,
                      "baseline_archive_sha256":ARC_SHA,"wall_seconds":round(monotonic()-start,3)})
    print(h["full_tiles"],h["native_first_unguarded_wrong"])
    for a,v in t["targets"].items():
        print(a,v["sections_both_probes"],{k:[z["n"],z["min"],z["max"]] for k,z in v["paths"].items()},
              v["paired_hits"],v["paired_faster"],v["paired_means"])


if __name__=="__main__":
    main()
