"""Host C11 + companion LLVM 20 (actual ELF instructions, no official score)."""
from collections import Counter, defaultdict
import ctypes as ct
import gzip
import importlib.util
import inspect
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile

import llvmlite.binding as llvm
from layout import FN,HERE,R05,ROOT,SIGN,U,build,emit,feed,flat_build,flat_emit,flat_feed,sha

ZIP = R05/"measurement/artifact-48755072668.zip"
ZS = "23fca8599904704734047723a341e658d65b3854d9b1a923ad7e14457e43c1df"
REF = ROOT/".runtime/eik-r01/template.c"
HEADER = REF.with_name("eik.h")
TRACER = R05/"quotient-map/trace.py"
BASE = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
TS = ("rv32im","thumbv6m")


def get_grid():
    assert sha(ZIP.read_bytes())==ZS
    lanes = defaultdict(list)
    with ZipFile(ZIP) as z:
        raw=z.read("r05-public-portfolio.jsonl.gz")
        meta=json.loads(z.read("r05-public-portfolio.json"))
        assert meta["source_sha256"]["50"]==BASE and sha(raw)==meta["raw_sha256"]
        for line in gzip.decompress(raw).splitlines():
            t,f,x,_,costs=json.loads(line)
            lanes[t,f].append((int(x,16),costs["50"]))
    assert len(lanes)==6 and all(len(v)==6728 for v in lanes.values())
    for f in FN:
        assert [x for x,_ in lanes[TS[0],f]]==[x for x,_ in lanes[TS[1],f]]
    return lanes,meta


def grid(layout,flat):
    lanes,_=get_grid()
    words={}
    for f,(_,rows) in layout.items():
        group={w for w,_ in lanes[TS[0],f]}
        # Every signed exponent, the endpoints of every active cell, and
        # an equally spaced stencil on which low-word quadratics can be checked.
        for p in range(512):
            group.update((p<<23)+j for j in (0,1,U-1))
        for t,_,w,k,_ in rows:
            if flat and t<SIGN:
                continue
            for sg in ((0,SIGN) if f=="tanh" and not flat else (0,)):
                base=w|sg
                group.update(base+j for j in (0,1,(1<<k)-2,(1<<k)-1))
                bits=7 if flat else 3
                group.update(base+(j<<(k-bits)) for j in range(1<<bits))
        words[f]=sorted(group)
    return words


def host(layout,words,prefix):
    assert sha(REF.read_bytes())=="3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"
    assert sha(HEADER.read_bytes())=="a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
    flags=["-std=c11","-O2","-ffreestanding","-fno-builtin","-Werror",
           "-fsanitize=undefined","-fsanitize-undefined-trap-on-error","-static-libgcc","-shared"]
    records=[]
    with tempfile.TemporaryDirectory(dir=HERE,prefix="scratch-") as td:
        dll=Path(td)/("probe.dll" if os.name=="nt" else "probe.so")
        env=dict(os.environ,TEMP=td,TMP=td,TMPDIR=td)
        cc=os.environ.get("CC","gcc")
        version=subprocess.check_output([cc,"-dumpfullversion"],env=env,cwd=td,timeout=8).decode().strip()
        subprocess.run([cc,*flags,"-include",str(HEADER),str(HERE/(prefix+"probe.c")),str(REF),"-o",str(dll)],
                       cwd=td,env=env,timeout=30,check=True)
        lib=ct.CDLL(str(dll))
        try:
            for f in FN:
                ref=getattr(lib,"eik_"+f)
                run=getattr(lib,"probe_"+f)
                ref.argtypes,ref.restype=[ct.c_uint32],ct.c_uint32
                run.argtypes,run.restype=[ct.c_uint32]*2,ct.c_uint32
                for w in words[f]:
                    i,r,kind=(flat_feed if prefix else feed)(f,w,layout[f])
                    y=ref(w)
                    observed=run(w,r)
                    assert y==observed,(f,hex(w),i,hex(r),kind,hex(y),hex(observed))
                    raw=run(w,0)
                    records.append([f,w,i,r,kind,y,raw])
        finally:
            if os.name=="nt":
                from _ctypes import FreeLibrary
                FreeLibrary(lib._handle)
    info={"gcc":version,"flags":flags,"template_sha256":sha(REF.read_bytes()),
          "header_sha256":sha(HEADER.read_bytes()),"probes":len(records),
          "nonzero_R":sum(r!=0 for f,w,i,r,k,y,b in records),
          "wrong_if_R_removed":sum(y!=b for f,w,i,r,k,y,b in records)}
    return records,info


def tracer():
    assert sha(TRACER.read_bytes())=="be1bf1d01bd7e237d477ed48516e8caa291603ba90c35a48792a13e781f71421"
    mod=importlib.util.spec_from_file_location("exec_bytes",TRACER)
    t=importlib.util.module_from_spec(mod)
    mod.loader.exec_module(t)
    for f,lhs,rhs in (
        (t.rv32,"r[1], r[2], r[10] = STOP, STACK, word","r[1], r[2], r[10], r[11] = STOP, STACK, *word"),
        (t.thumb,"r[0], r[13], r[14] = word, STACK, STOP | 1","r[0], r[1], r[13], r[14] = *word, STACK, STOP | 1"),
    ):
        src=inspect.getsource(f)
        assert src.count(lhs)==1
        if f is t.thumb:
            anchor="        elif h & 0xff00 == 0xb000:"
            assert src.count(anchor)==1
            src=src.replace(anchor,"""        elif h & 0xffc0 == 0xb280:  # UXTH
            r[rd] = r[rs] & 65535
        elif h & 0xffc0 == 0xb200:  # SXTH
            r[rd] = signed(r[rs] & 65535,16) & MASK
"""+anchor)
        exec(src.replace(lhs,rhs),vars(t))
    return t


def measure(ir,records,prefix):
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    t=tracer()
    result={}
    for target,triple,cpu,feat,run in (
        (TS[0],"riscv32-unknown-none-elf","generic-rv32","+m,-c",t.rv32),
        (TS[1],"thumbv6m-none-eabi","cortex-m0plus","",t.thumb)
    ):
        tm=llvm.Target.from_triple(triple).create_target_machine(
            cpu=cpu,features=feat,opt=2,reloc="static",codemodel="small")
        mod=llvm.parse_assembly(ir)
        mod.triple=triple
        mod.data_layout=str(tm.target_data)
        mod.verify()
        pb=llvm.create_pass_builder(tm,llvm.create_pipeline_tuning_options(speed_level=2))
        pb.getModulePassManager().run(mod,pb)
        mod.verify()
        obj=tm.emit_object(mod)
        asm=tm.emit_assembly(mod).encode("ascii")
        (HERE/(prefix+target+".s")).write_bytes(asm)
        images={f:t.image(obj,"probe_"+f) for f in FN}
        paths=defaultdict(list)
        for entry in records:
            f,w,i,r,kind,y=entry[:6]
            start,maps,sizes,reloc=images[f]
            got,n=run(start,maps,(w,r))
            assert got==y,(target,f,hex(w),hex(r),n,hex(y),hex(got))
            paths[f+"/"+kind].append((w,y,n))
            entry.append(n)
        result[target]={"elf_sha256":sha(obj),"asm_sha256":sha(asm),"sections":sizes,"sum":sum(sizes.values()),
                        "relocations":reloc,"counts":{key:t.aggregate(v) for key,v in sorted(paths.items())}}
    return result


def main(flat=False):
    prefix="flat-" if flat else ""
    data=flat_build() if flat else build()
    c,ir=(flat_emit if flat else emit)(data)
    (HERE/(prefix+"probe.c")).write_bytes(c)
    records,host_info=host(data,grid(data,flat),prefix)
    print(host_info,flush=True)
    targets=measure(ir,records,prefix)
    trace=gzip.compress("".join(json.dumps(row)+"\n" for row in records).encode("ascii"),mtime=0)
    (HERE/(prefix+"trace.jsonl.gz")).write_bytes(trace)
    result={"label":"Development; extra R argument, exact nonlinear correction supplied externally.",
            "columns":["function","w","row_or_minus_1","R","kind","y","y_if_R_zero",*TS],
            "grid_zip_sha256":ZS,"source_sha256":sha(c),"companion_ir_sha256":sha(ir.encode("ascii")),
            "cells":{f:dict(Counter(r[-1] for r in rows)) for f,(_,rows) in data.items()},
            "host":host_info,"llvm":llvm.llvm_version_info,"tracer_sha256":sha(TRACER.read_bytes()),
            "trace_sha256":sha(trace),"targets":targets}
    (HERE/(prefix+"result.json")).write_bytes((json.dumps(result,indent=2)+"\n").encode("ascii"))
    for t,d in targets.items():
        print(t,d["sum"],{k:(v["min"],v["max"]) for k,v in d["counts"].items()})


if __name__=="__main__":
    assert sys.argv[1:] in ([],["flat"])
    main(bool(sys.argv[1:]))
