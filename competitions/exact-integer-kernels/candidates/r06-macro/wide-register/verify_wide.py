"""Local exact-c differential + LLVM instruction replays, no scored words."""
from collections import Counter, defaultdict
import ctypes as C
import gzip
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory
import time

import llvmlite.binding as llvm

from emit import HERE, LIM, write
from envelope import FN

# emit.py installs the sibling's read-only harness path. No atlas is written.
from verify import build_trace, PINNED, RT

SIGN=1<<31
FRAC=1<<23
WIDTH=127
WIDE_BINS=tuple(range(-31,8))
GRID_BINS=(-127,-126,-100,-64,-32)+WIDE_BINS+(8,16,48,126,127,128)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def arithmetic_audit():
    assert all((n*10923)>>15 == n//3 for n in range(8192))
    assert all((n*2185)>>15 == n//15 for n in range(1024))
    def div3(n):
        return (((n>>7)*349526)+(((n&127)*349526)>>7))>>13
    assert all(div3(n)==n//3 for n in range(1<<19))
    v=65535
    p=v*v>>16
    c3=p*v
    assert max(v*v,p*p,c3,(p*p>>16)*v) < 1<<32
    assert ((1<<19)*349526)>>7 < 1<<32
    assert (1<<25)+(1<<23)+(1<<19)<1<<32
    for a in range(6,14):
        # Worst mantissa bounds and all active shift counts.
        assert c3>>(2*a+7) < 8192 and c3>>(2*a+8) < 8192
        assert c3>>(2*a+1) < 1<<19
        assert p*p>>(3*a+8) < 8192
        assert (p*p>>16)*v>>(4*a-2) < 1024
        from fractions import Fraction as Q
        # 2^18 bound on the omitted lower limbs of the normalized cube.
        e=1+Q(1<<18,3<<(2*a+1))
        assert e <= 2+(11>>(2*(a-6))), (a,e)
        assert 1+Q(1<<17,1<<(8+a)) <= 2+(512>>a)
    return {"div3_short_inputs":8192,"div15_inputs":1024,"div3_long_inputs":1<<19,
            "active_exponent_bounds_checked":list(range(-13,-5))}


def build_native(build):
    for p,v in PINNED.items():
        assert sha(p)==v,(p,sha(p))
    cb=build/"wrap.c"
    cb.write_text("\n".join(
        f"uint32_t wr_{f}(uint32_t);\nuint32_t wrap_{f}(uint32_t w) {{\n"
        f"  uint32_t r=wr_{f}(w);\n  return r {'|| !w ' if f=='tanh' else ''}? r : eik_{f}(w);\n}}"
        for f in FN)+"\n",encoding="ascii",newline="\n")
    cc=os.environ.get("CC","gcc")
    dyn=build/"wide.dll"
    env=os.environ | {k:str(build) for k in ("TMP","TEMP","TMPDIR")}
    subprocess.run([cc,"-std=c11","-O2","-ftrapv","-static-libgcc","-pedantic-errors",
                    "-ffreestanding","-fno-builtin","-shared",
                    "-include",str(RT/"eik.h"),str(HERE/"wide.c"),str(cb),
                    str(RT/"template.c"),"-o",str(dyn)],cwd=HERE,env=env,check=True,timeout=35)
    lib=C.CDLL(str(dyn))
    for prefix in ("wr_","wrap_","eik_"):
        for f in FN:
            cmd=getattr(lib,prefix+f)
            cmd.argtypes=(C.c_uint32,)
            cmd.restype=C.c_uint32
    return lib


def qual(f,w,y):
    if w&0x7fffffff>=LIM>>1:
        assert y==0
        return "outside"
    return "certified" if y!=0 or (f=="tanh" and w==0) else "handoff"


def binade_grid():
    rows=[]
    for e in GRID_BINS:
        for s in (0,1):
            for i in range(WIDTH):
                m=((2*i+1)*FRAC)//(2*WIDTH)
                w=((e+127)<<23)|(s<<31)|m
                rows.append((e,s,w))
    return rows


def moments(a):
    if not a:
        return {"n":0}
    return {"n":len(a),"min":min(a),"max":max(a),"mean":sum(a)/len(a)}


def native_audit(lib):
    by_fn={}
    inputs=binade_grid()
    costs=Counter()
    fgrid={}
    witness={}
    typetable={}
    for f in FN:
        direct=getattr(lib,"wr_"+f)
        fallback=getattr(lib,"wrap_"+f)
        exact=getattr(lib,"eik_"+f)
        primary={}
        for e,s,w in inputs:
            primary[w]=direct(w)
        extras={0,1,0x007fffff,0x00800000,SIGN,SIGN|1,0x807fffff,0x80800000,
                0x7f7fffff,0xff7fffff,0x7f800000,0xff800000,0x7f800001,0xff800001,
                0x7fc00000,0xffffffff,0x3cffffff,0x3d000000,0x3d000001,
                0xbcffffff,0xbd000000,0xbd000001}
        for a in range(6,32):
            base=(127-a)<<23
            # Language-known input exponent seams, not inverse thresholds.
            for s in (0,SIGN):
                extras.update(w|s for w in range(base-3,base+4))
                if f=="tanh" and a<=13:
                    extras.update(w|s for w in range(base,base+2048))
                if f!="tanh":
                    k=a+(f=="sigmoid")-(s!=0)
                    if k<25:
                        half=1<<(k-1)
                        aligned=(1<<23)|(half)
                        if (aligned&((1<<k)-1))==half:
                            extras.update((base+(aligned-(1<<23))+i)|s for i in (-2,-1,0,1,2))
        all_w=sorted(set(primary)|extras)
        n=Counter()
        seams=defaultdict(set)
        for w in all_w:
            y=primary[w] if w in primary else direct(w)
            want=exact(w)
            tag=qual(f,w,y)
            n[tag]+=1
            assert (fallback(w) if tag!="certified" else y)==want,(f,hex(w),hex(y),hex(want))
            if tag=="handoff":
                witness.setdefault(f,{"outcome":"handoff","w":hex(w),"reference":hex(want)})
            if tag=="certified":
                e=((w>>23)&255)-127
                o=((y>>23)&255)-127
                seams[e].add(o)
                if f=="tanh" and w not in (0,SIGN) and e!=o:
                    witness.setdefault("tanh_prior_binade",{"w":hex(w),"reference":hex(want),
                                                            "input_binade":e,"output_binade":o})
        by_fn[f]=dict(n=len(all_w),paths=dict(n))
        fgrid[f]=primary
        typetable[f]={e:sorted(v) for e,v in seams.items()}
    w0=0x3c800000
    tc=getattr(lib,"wr_tanh")
    te=getattr(lib,"eik_tanh")
    seam=[]
    for w in (w0,w0+1,w0+681,w0+682,w0+683,w0+684,w0+685):
        seam.append([hex(w),hex(tc(w)),hex(te(w))])
    witness["fixed_tanh_e_minus6_seam"]=seam
    return fgrid,by_fn,witness,typetable


def target_audit(fgrid):
    tr=build_trace()
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    result={}
    bins=binade_grid()
    for abi,triple,cpu,feat,run in (
        ("rv32im","riscv32-unknown-elf","generic-rv32","+m,-c",tr.rv32),
        ("thumbv6m","thumbv6m-none-eabi","cortex-m0plus","",tr.thumb),
    ):
        tm=llvm.Target.from_triple(triple).create_target_machine(
            cpu=cpu,features=feat,opt=2,reloc="static",codemodel="small")
        m=llvm.parse_assembly((HERE/"wide.ll").read_text(encoding="ascii"))
        m.triple,m.data_layout=triple,str(tm.target_data)
        m.verify()
        pb=llvm.create_pass_builder(tm,llvm.create_pipeline_tuning_options(speed_level=2))
        pb.getModulePassManager().run(m,pb)
        obj=tm.emit_object(m)
        asm=HERE/f"wide-{abi}.s"
        asm.write_text(tm.emit_assembly(m),encoding="ascii",newline="\n")
        rows=[]
        raw=bytearray()
        for i,f in enumerate(FN):
            s,maps,sec,rel=tr.image(obj,entry_symbol="wr_"+f)
            per=defaultdict(lambda: defaultdict(list))
            for e,sign,w in bins:
                y,n=run(s,maps,w)
                assert y==fgrid[f][w],(abi,f,hex(w),hex(y),hex(fgrid[f][w]))
                g=qual(f,w,y)
                per[e,sign][g].append(n)
                per[e,sign]["all"].append(n)
                raw.extend(struct.pack("<4I",i,w,y,n))
            for (e,sign),spots in sorted(per.items()):
                rows.append(dict(function=f,e=e,sign=sign,paths={k:moments(v) for k,v in spots.items()}))
        out=HERE/f"wide-trace-{abi}.bin.gz"
        out.write_bytes(gzip.compress(raw,mtime=0))
        result[abi]=dict(rows=rows,trace=out.name,trace_sha256=sha(out),unpacked_sha256=hashlib.sha256(raw).hexdigest(),
                         trace_records=len(raw)//16,elf_sha256=hashlib.sha256(obj).hexdigest(),
                         asm_sha256=sha(asm),sections=sec,relocs=rel,code_and_tables=sum(sec.values()))
    return result


def main():
    start=time.monotonic()
    write()
    finite=arithmetic_audit()
    with TemporaryDirectory(dir=HERE,prefix="verify-") as tmp:
        lib=build_native(Path(tmp))
        fgrid,counts,witness,ob=native_audit(lib)
        if os.name=="nt":
            import _ctypes
            _ctypes.FreeLibrary(lib._handle)
        del lib
    target=target_audit(fgrid)
    report=dict(status="PASS", arithmetic=finite, native_counts=counts,
        witness=witness, output_binade_census=ob,
        source_sha256={name:sha(HERE/name) for name in ("wide.c","wide.ll","emit.py","verify_wide.py")},
        pinned_sha256={p.name:v for p,v in PINNED.items()},
        dependency_sha256={name:sha(HERE.parent/"inverse-atlas"/name) for name in ("build_atlas.py","verify.py")},
        target_scope="C-equivalent companion LLVM ELF; isolated probe dispatch and return counted; "
                     "actual exact-c terminal invoked on host only",
        llvm=list(llvm.llvm_version_info),table_bytes=0,
        grid=dict(mantissa_trials_per_labeled_bin=WIDE_BINS and WIDTH, exponent_bins=GRID_BINS),
        trace_schema="LE32 function_id (exp,sigmoid,tanh), word, output_or_0, retired_instructions",
        target=target,wall_seconds=time.monotonic()-start)
    (HERE/"verify.json").write_text(json.dumps(report,indent=2)+"\n",encoding="ascii")
    print(json.dumps(dict(native=counts,witness=witness,sections={t:r["sections"] for t,r in target.items()},
                          wall_seconds=report["wall_seconds"]),indent=2))


if __name__=="__main__":
    main()
