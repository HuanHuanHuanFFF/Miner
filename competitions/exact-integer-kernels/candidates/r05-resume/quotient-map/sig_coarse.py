"""Exact high output rank from one table load and carry, NOT a full sigmoid.

python -B sig_coarse.py

The sole payload is the numerical midpoint threshold for each coarse rank.
Rows use a built-in unsigned carry instead of a runtime compare.
"""

import ctypes as ct
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR, localcontext
from fractions import Fraction as F
import gzip
import json
from pathlib import Path
import struct
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

import numpy as np

from exp_leaf import Program, c_oracle
from quotient import DLL, HERE, N, PARENT, PARENT_SHA, ptr, sha
from sig_rank import AWAY, BLOCKS, END, START, STEP, biased_rank, thumb_extend


def build_map():
    lo0, hi0 = biased_rank(Decimal(1))
    lo1, hi1 = biased_rank(Decimal(2))
    assert lo0//1 == hi0//1 and lo1//1 == hi1//1
    j0, j1 = (lo0//1) >> 11, (lo1//1) >> 11
    threshold = []
    for j in range(j0+1,j1+1):
        # Midpoint just below the first word in output bucket j.
        numerator = 2*((j<<11)-0x3e800000)-1
        denominator = (1<<25)-numerator
        with localcontext(prec=70) as c:
            c.rounding = ROUND_FLOOR
            lower_ratio = Decimal(numerator)/denominator
            c.rounding = ROUND_CEILING
            upper_ratio = Decimal(numerator)/denominator
            low = (F(lower_ratio.ln().next_minus())-1)*N
            high = (F(upper_ratio.ln().next_plus())-1)*N
        assert low//1 == high//1
        u = int(low//1)+1
        assert 0 < u <= N
        if u < N:
            threshold.append(u)
    assert all(b-a>STEP for a,b in zip(threshold,threshold[1:]))
    rows, j, k = [],j0,0
    crosses = 0
    for l in range(0,N,STEP):
        if k<len(threshold) and threshold[k]==l:
            j += 1
            k += 1
        cut = threshold[k]-l if k<len(threshold) else STEP
        cut = min(cut,STEP)
        assert 1<=cut<=STEP
        crosses += cut<STEP
        rows.append((j<<13)+(8192-cut))
        assert rows[-1]+STEP-1 < 1<<32
        if cut<STEP:
            j += 1
            k += 1
    assert k==len(threshold) and len(rows)==BLOCKS
    return rows,threshold,crosses


def program():
    p = Program("sig_coarse")
    f=p.let
    f("u","sub","x",START)
    f("i","lshr","u",12)
    p.guard(f("outside","ugt","i",2047),0)
    f("word","load","i")
    f("r","and","u",4095)
    f("sum","add","word","r")
    f("bucket","lshr","sum",13)
    p.out=f("result","shl","bucket",11)
    return p


def worker(build):
    from trace import aggregate, image, llvm, rv32

    tab,threshold,crosses = build_map()
    p=program()
    c=build/"coarse.c"
    c.write_text("/* Exact high 21 output bits only; don't call as sigmoid. */\n"
        "static const uint32_t anchors[2048] = {\n"+
        "".join("    "+", ".join(f"0x{x:08x}u" for x in tab[i:i+8])+",\n" for i in range(0,len(tab),8))+
        "};\n\n"+p.c(),encoding="ascii",newline="\n")
    ir="@anchors = internal unnamed_addr constant [2048 x i32] ["+", ".join(f"i32 {v}" for v in tab)+"], align 4\n\n"+p.ir()
    (build/"coarse.ll").write_text(ir,encoding="ascii",newline="\n")
    d=build/"driver.c"
    d.write_text("uint32_t leaf_sig_coarse(uint32_t);\n"
                 "void bulk(uint32_t x,uint32_t n,uint32_t *out) {"
                 "for(uint32_t i=0;i<n;++i) out[i]=leaf_sig_coarse(x+i); }\n",encoding="ascii")
    lib=build/("sigcoarse"+DLL)
    from quotient import gcc, PTR
    gcc(build,"-ffreestanding","-fno-builtin","-include","stdint.h",c,d,"-o",lib)
    l=ct.CDLL(str(lib))
    f=l.bulk
    f.argtypes,f.restype=[ct.c_uint32,ct.c_uint32,PTR],None
    assert sha(PARENT)==PARENT_SHA
    ref=c_oracle(build,PARENT,"sigcref")
    native,true=[np.empty(N,np.uint32) for _ in range(2)]
    f(START,N,ptr(native))
    ref(0,START,N,ptr(true))
    assert np.array_equal(native,(true>>11)<<11)
    assert threshold==list(map(int,np.flatnonzero(np.diff(native))+1))
    ret=ct.c_uint32()
    for x in AWAY:
        f(x,1,ct.byref(ret))
        assert ret.value==0
    grid=sorted({START+2048*i+j for i in range(4096) for j in (0,2047,(977*i+503)&2047)})
    boundary=sorted({START+t+d for t in threshold for d in (-1,0)}-set(grid))
    report={"scope":"exact output coarse rank (RNE word with low 11 bits cleared), no fine output",
        "c_sha256":sha(c),"ir_sha256":sha(ir.encode("ascii")),
        "reference_sha256":PARENT_SHA,"seed":None,"inputs":N,"mismatch_vs_host_parent_coarse":0,
        "thresholds":len(threshold),"blocks_with_transition_interior":crosses,
        "threshold_offsets_le_sha256":sha(struct.pack(f"<{len(threshold)}I",*threshold)),
        "grid_n":len(grid),"boundary_n":len(boundary),"range_miss_n":len(AWAY),
        "grid_sha256":sha(struct.pack(f"<{len(grid)+len(boundary)+len(AWAY)}I",*grid,*boundary,*AWAY)),
        "targets":{}}
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    report["llvm"]=llvm.llvm_version_info
    thumb=thumb_extend()
    raw=bytearray()
    for name,triple,cpu,fs,run in (
        ("rv32im","riscv32-unknown-elf","generic-rv32","+m,-c",rv32),
        ("thumbv6m","thumbv6m-none-eabi","cortex-m0plus","",thumb)):
        m=llvm.parse_assembly(ir)
        tm=llvm.Target.from_triple(triple).create_target_machine(cpu=cpu,features=fs,opt=2,reloc="static",codemodel="small")
        m.triple,m.data_layout=triple,str(tm.target_data)
        m.verify()
        pb=llvm.create_pass_builder(tm,llvm.create_pipeline_tuning_options(speed_level=2))
        pb.getModulePassManager().run(m,pb)
        obj=tm.emit_object(m)
        (build/f"coarse-{name}.o").write_bytes(obj)
        (build/f"coarse-{name}.s").write_text(tm.emit_assembly(m),encoding="ascii")
        entry,maps,sz,rel=image(obj,p.name)
        paths=[]
        for seq in (grid,boundary,AWAY):
            group=[]
            for x in seq:
                y,ic=run(entry,maps,x)
                assert y==(int(native[x-START]) if START<=x<END else 0),(name,x,y)
                group.append((x,y,ic))
            paths.append(group)
        g,b,o=paths
        blob=b"".join(struct.pack("<III",*r) for q in paths for r in q)
        report["targets"][name]={"sections":sz,"code_table_bytes":sum(sz.values()),"reloc":rel,
             "elf_sha256":sha(obj),"mismatch":0,"grid":aggregate(g),"midpoint_edges":aggregate(b),"outside":aggregate(o),
             "trace_offset":len(raw),"trace_bytes":len(blob),"trace_sha256":sha(blob)}
        raw.extend(blob)
        print(name,aggregate(g)["mean"],"coarse only",file=sys.stderr,flush=True)
    gz=gzip.compress(raw,mtime=0)
    (HERE/"sig-coarse-traces.bin.gz").write_bytes(gz)
    report["archive"]={"file":"sig-coarse-traces.bin.gz","format":"<III input,coarse_word,retired; grid,edges,misses",
         "raw_sha256":sha(raw),"gzip_sha256":sha(gz)}
    (HERE/"sig-coarse-probe.c").write_bytes(c.read_bytes())
    (HERE/"sig-coarse-receipt.json").write_text(json.dumps(report,indent=2)+"\n",encoding="ascii")


if __name__=="__main__":
    if len(sys.argv)==2:
        b=Path(sys.argv[1]).resolve()
        assert b.parent==HERE
        worker(b)
    else:
        assert len(sys.argv)==1
        with TemporaryDirectory(dir=HERE,prefix="sig-coarse-") as b:
            sp.run([sys.executable,"-B",__file__,b],check=True)
