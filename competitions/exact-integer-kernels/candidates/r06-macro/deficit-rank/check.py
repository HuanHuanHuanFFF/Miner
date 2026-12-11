"""Independent exact-c, exact host coverage counts, dual-ISA ELF replay."""
from collections import Counter, defaultdict
import ctypes as C
import gzip
import hashlib
import json
import math
import os
import struct
import subprocess
from tempfile import TemporaryDirectory
import time

import llvmlite.binding as llvm

from deficit import HERE, LO0, HI0, LO1, HI1, NEGBASE, SAT, SIGN, ENTRIES, write
from verify import build_trace, PINNED, RT


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def host(path):
    for p,v in PINNED.items():
        assert sha(p)==v,(p,sha(p))
    run=path/"driver.c"
    run.write_text("""\
uint32_t dr_sigmoid(uint32_t);
uint32_t dr_tanh(uint32_t);
uint32_t count_accepted(uint32_t lo, uint32_t hi, uint32_t fn, uint32_t sign)
{
    uint32_t n=0;
    for (uint32_t z=lo; z<hi; ++z) {
        uint32_t w=(z-(fn<<23)) | (sign<<31);
        uint32_t r=fn ? dr_tanh(w) : dr_sigmoid(w);
        n += r != 0;
    }
    return n;
}
""",encoding="ascii")
    dll=path/"probe.dll"
    cc=os.environ.get("CC","gcc")
    env=os.environ | {k:str(path) for k in ("TMP","TEMP","TMPDIR")}
    subprocess.run([cc,"-std=c11","-O2","-pedantic-errors","-ftrapv","-static-libgcc",
                    "-ffreestanding","-fno-builtin","-shared","-include",str(RT/"eik.h"),
                    str(HERE/"probe.c"),str(run),str(RT/"template.c"),"-o",str(dll)],
                   check=True,cwd=HERE,env=env,timeout=40)
    lib=C.CDLL(str(dll))
    for name in (*ENTRIES,"eik_sigmoid","eik_tanh","count_accepted"):
        fn=getattr(lib,name)
        fn.argtypes=(C.c_uint32,)*(4 if name=="count_accepted" else 1)
        fn.restype=C.c_uint32
    return lib


def to_w(z,f,s):
    return (z-(f<<23))|(s<<31)


def coords(en,w):
    f=int(en.startswith("dr_tanh"))
    s=w>>31
    z=(w&(SIGN-1))+(f<<23)
    if LO0<=z<HI0 and (not en.endswith("_hi")):
        return z,f,s,"central"
    if LO1<=z<HI1 and (f or not s):
        return z,f,s,"outer"
    return z,f,s,"outside"


def candidate_nominal(z,f,s,region,tab):
    k=6 if f else 7-2*s
    off=z-(LO0 if region=="central" else LO1)
    step=12 if region=="central" else 14
    a=tab[(region=="outer")][off>>step]
    h=(off&((1<<step)-1))-(1<<(step-1))
    if region=="central":
        slope=(a>>9)-((a>>13)**2>>14)
        y=a-((slope*h)>>14)
        n=(y+(1<<(k-1)))>>k
    else:
        fac=(1<<18)-(h>>2)
        p=a*fac
        n=(p+(1<<(17+k)))>>(18+k)
    if not f and s:
        return NEGBASE+n
    return (SAT-n)|((s&f)<<31)


def domains():
    for name,a,b,ds in (("central",LO0,HI0,12),("outer",LO1,HI1,14)):
        for f,s in ((0,0),(0,1),(1,0),(1,1)):
            if name=="outer" and not f and s:
                continue
            yield name,a,b,ds,f,s


def dev_inputs():
    ids={name:set() for name in ENTRIES}
    extras=(0,1,SIGN,SIGN|1,0x7f800000,0xff800000,0x7f800001,0xffffffff)
    for s in (0,1):
        for f in (0,1):
            nm="dr_tanh" if f else "dr_sigmoid"
            ids[nm].update(extras)
            ids[nm+"_hi"].update(extras)
            z0=[LO0-1,LO0,LO0+1,HI0-1,HI0,HI0+1,
                LO1-1,LO1,LO1+1,HI1-1,HI1,HI1+1]
            ids[nm].update(to_w(z,f,s) for z in z0)
            ids[nm+"_hi"].update(to_w(z,f,s) for z in z0)
    for nm,a,b,ds,f,s in domains():
        lab="dr_tanh" if f else "dr_sigmoid"
        n=1<<ds
        for j,z in enumerate(range(a,b,n)):
            # Endpoints and an affine stratum phase, no corpus words.
            offsets=(0,1,n//4,n//2-1,n//2,n//2+1,3*n//4,n-2,n-1,
                     (3779*j+137)&(n-1))
            for i in offsets:
                w=to_w(z+i,f,s)
                ids[lab].add(w)
                if nm=="outer":
                    ids[lab+"_hi"].add(w)
    return {k:sorted(v) for k,v in ids.items()}


def gauss_mass(f,s,a,b):
    # Use only analytic masses, not the parent score envelope.
    def x(w):
        e=((w>>23)&255)-150
        return ((1<<23)|(w&0x7fffff))*2.**(e-f)
    def g(sd):
        return (math.erf(x(b)/(sd*math.sqrt(2)))-math.erf(x(a)/(sd*math.sqrt(2))))/2
    return .8*g(3)+.2*g(1)


def native(lib,tab):
    cov={}
    for nm,a,b,ds,f,s in domains():
        key=f"{nm}/{('tanh' if f else 'sigmoid')}{'-' if s else '+'}"
        n=lib.count_accepted(a,b,f,s)
        cov[key]={"words":b-a,"certified":n,"handoff":b-a-n,
                  "typical_analytic_mass":gauss_mass(f,s,a,b),
                  "wide_analytic_mass":(b-a)/((1<<23)*78)}
    result={}
    first_bad={}
    refs={}
    verdict=defaultdict(Counter)
    for n,words in dev_inputs().items():
        fn=getattr(lib,n)
        outs={}
        for w in words:
            z,f,s,region=coords(n,w)
            v=fn(w)
            x=(f,w)
            if x not in refs:
                refs[x]=(lib.eik_tanh(w) if f else lib.eik_sigmoid(w))
            y=refs[x]
            if region=="outside":
                assert v==0,n
            else:
                assert v==0 or v==y,(n,hex(w),hex(v),hex(y))
                nom=candidate_nominal(z,f,s,region,tab)
                if not v and nom!=y:
                    first_bad.setdefault(region,dict(entry=n,w=hex(w),z=hex(z),fn=f,
                        without_guard=hex(nom),exact_c=hex(y)))
            tag=("certified" if v else "handoff") if region!="outside" else region
            verdict[n][region+"/"+tag]+=1
            outs[w]=v
        result[n]=outs
    assert set(first_bad)=={"central","outer"}
    return result,cov,len(refs),verdict,first_bad


def stats(x):
    return {"n":len(x),"min":min(x),"max":max(x),"mean":sum(x)/len(x)}


def target(data):
    tr=build_trace()
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    total={}
    for arch,cpu,triple,features,run in (
        ("rv32im","generic-rv32","riscv32-unknown-elf","+m,-c",tr.rv32),
        ("thumbv6m","cortex-m0plus","thumbv6m-none-eabi","",tr.thumb),
    ):
        tm=llvm.Target.from_triple(triple).create_target_machine(
            cpu=cpu,features=features,opt=2,reloc="static",codemodel="small")
        m=llvm.parse_assembly((HERE/"probe.ll").read_text(encoding="ascii"))
        m.triple,m.data_layout=triple,str(tm.target_data)
        m.verify()
        pb=llvm.create_pass_builder(tm,llvm.create_pipeline_tuning_options(speed_level=2))
        pb.getModulePassManager().run(m,pb)
        o=tm.emit_object(m)
        path=HERE/f"probe-{arch}.s"
        path.write_text(tm.emit_assembly(m),encoding="ascii",newline="\n")
        by={}
        raw=bytearray()
        for i,(name,words) in enumerate(data.items()):
            start,ms,sections,relocs=tr.image(o,entry_symbol=name)
            rs=defaultdict(list)
            for w,e in words.items():
                try:
                    y,n=run(start,ms,w)
                except Exception as x:
                    raise RuntimeError((arch,name,hex(w))) from x
                assert y==e,(arch,name,hex(w),hex(y),hex(e))
                z,f,s,region=coords(name,w)
                tag=("certified" if y else "handoff") if region!="outside" else region
                sign=("-" if s else "+") if region!="outside" else ""
                rs[f"{region}{sign}/{tag}"].append(n)
                raw.extend(struct.pack("<4I",i,w,y,n))
            by[name]={k:stats(v) for k,v in sorted(rs.items())}
        p=HERE/f"probe-path-{arch}.bin.gz"
        p.write_bytes(gzip.compress(raw,mtime=0))
        total[arch]={"retired":by,"sections":sections,"relocs":relocs,"code_and_table":sum(sections.values()),
                     "trace":p.name,"trace_sha256":sha(p),"trace_records":len(raw)//16,
                     "trace_raw_sha256":hashlib.sha256(raw).hexdigest(),"asm_sha256":sha(path),
                     "elf_sha256":hashlib.sha256(o).hexdigest()}
    return total


def main():
    start=time.monotonic()
    tab=write()
    with TemporaryDirectory(dir=HERE,prefix="native-") as directory:
        from pathlib import Path
        lib=host(Path(directory))
        data,cov,num,verdict,bad=native(lib,tab)
        if os.name=="nt":
            import _ctypes
            _ctypes.FreeLibrary(lib._handle)
        del lib
    targ=target(data)
    result={"status":"PASS","source_sha256":{n:sha(HERE/n) for n in ("probe.c","probe.ll","deficit.py","check.py")},
            "read_only_SHA256":{n:sha(HERE.parent/"inverse-atlas"/n) for n in ("build_atlas.py","verify.py")},
            "independent_exact_c_pins":{p.name:v for p,v in PINNED.items()},
            "exact_c_distinct_function_word_pairs":num,
            "dev_outcomes":verdict,"full_host_coverage_counts":cov,"guard_counterexamples":bad,
            "raw_format":"LE32 entry index in ENTRIES order, input, output_or_zero, full prefix retired",
            "table_bytes":1536,"scope":"C-equivalent LLVM ELF replay; terminal exact-c body deliberately unmeasured",
            "llvm_version":list(llvm.llvm_version_info),"target":targ,"wall_seconds":time.monotonic()-start}
    (HERE/"check.json").write_text(json.dumps(result,indent=2)+"\n",encoding="ascii")
    print(json.dumps(dict(host=num,coverage=cov,counterexamples=bad,
                         target={a:r["retired"] for a,r in targ.items()},
                         wall_seconds=result["wall_seconds"]),indent=2))


if __name__=="__main__":
    main()
