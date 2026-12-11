"""Host source, standalone DAG decode, and O2 companion ELF retirement checks."""

from collections import Counter, defaultdict
import ctypes as ct
import gzip
import importlib.util
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile
from time import monotonic
from zipfile import ZipFile

from synth import HERE, PREFIX, ROOT, SPAN, WIDTH, cyc, sha, write_json

FUNCTIONS = ("exp","sigmoid","tanh")
SIGN = 1<<31
R05 = HERE.parents[1]/"r05-resume"
ARCHIVE = R05/"measurement/artifact-48755072668.zip"
ARC_SHA = "23fca8599904704734047723a341e658d65b3854d9b1a923ad7e14457e43c1df"
REF_SHA = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
TRACE = R05/"quotient-map/trace.py"
TRACE_SHA = "be1bf1d01bd7e237d477ed48516e8caa291603ba90c35a48792a13e781f71421"
HELPER = HERE.parent/"modular-rank-lift/common.py"
HEADER = ROOT/".runtime/eik-r01/eik.h"
REFERENCE = ROOT/".runtime/eik-r01/template.c"
U = ct.c_uint32


def load_helper():
    assert sha(TRACE.read_bytes())==TRACE_SHA
    spec = importlib.util.spec_from_file_location("dag_isa",HELPER)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m, m.isa()


def old_grid():
    assert sha(ARCHIVE.read_bytes())==ARC_SHA
    with ZipFile(ARCHIVE) as z:
        b = z.read("r05-public-portfolio.jsonl.gz")
        receipt = json.loads(z.read("r05-public-portfolio.json"))
    assert receipt["raw_sha256"]==sha(b) and receipt["source_sha256"]["50"]==REF_SHA
    out=defaultdict(dict)
    for line in gzip.decompress(b).splitlines():
        a,f,w,v,n = json.loads(line)
        out[a,f][int(w,16)] = [int(v,16),n["50"]]
    for f in FUNCTIONS:
        assert len(out["rv32im",f]) == 6728
        assert out["rv32im",f].keys() == out["thumbv6m",f].keys()
    return out


def grid(f, old):
    ws = set(old["rv32im",f])
    for s in (0,SIGN):
        ws.update(w|s for w in range(PREFIX,PREFIX+SPAN,251))
        ws.update(w|s for w in (0,1,0x7fffff,0x800000,PREFIX-1,
                               PREFIX+SPAN,PREFIX+SPAN+1,0x7f800000,0x7f800001,0x7fffffff))
        for b in range(PREFIX,PREFIX+SPAN+1,WIDTH):
            ws.update((b+d)|s for d in (-1,0,1))
    return sorted(ws)


def rows_and_graph(bank, snap):
    p=0
    meta=[]
    for i in range(snap["tiles"]):
        lane,w,y,d,root=struct.unpack_from("<5I",bank,p)
        p+=20
        assert lane==i//(SPAN//WIDTH) and w==PREFIX+(i%(SPAN//WIDTH))*WIDTH
        meta.append((y,d,root))
    graph=[]
    for level in snap["levels_leaf_first"]:
        n=level["unique_offset_normalized_nodes"]*(1 if level["packed_leaf"] else 8)
        graph.append(struct.unpack_from(f"<{n}I",bank,p))
        p+=4*n
    assert p==len(bank)
    return meta,graph


def model(w,f, meta,graph,levels):
    mag=w&(SIGN-1)
    if not PREFIX<=mag<PREFIX+SPAN:
        return 0,0
    lane=2*f+bool(w&SIGN) if f<2 else 4
    q,t=divmod(mag-PREFIX,WIDTH)
    anchor,d,g=meta[lane*(SPAN//WIDTH)+q]
    y=anchor+((d*t+WIDTH//2)//WIDTH)
    r=0
    # Independent radix decoder uses quotient/remainder (not bit selects
    # emitted by synth.py) and an unbounded signed correction accumulator.
    for k in range(len(graph)-1,-1,-1):
        level=levels[k]
        off=t//(8**k)%8
        bits=1<<level["offset_bits"]
        if level["packed_leaf"]:
            assert k==0
            g,e=0,(graph[k][g]//(bits**off))%bits
        else:
            g,e=divmod(graph[k][8*g+off],bits)
        r+=level["offset_bounds"][0]+e
    if f<2:
        transform=(1<<32)-1 if w&SIGN else 0
    else:
        transform=w&SIGN
    assert g==0 and 0<y+r<1<<32
    return (y+r)^transform,y^transform


def native(fixed,grid,snap):
    for p,k in ((HEADER,"header_sha256"),(REFERENCE,"template_sha256")):
        assert sha(p.read_bytes())==fixed["reference"][k]
    cc=os.environ.get("CC","gcc")
    flags=["-std=c11","-O2","-ffreestanding","-fno-builtin","-ftrivial-auto-var-init=zero",
           "-fsanitize=undefined","-fsanitize-undefined-trap-on-error","-include",str(HEADER)]
    pack=(HERE/"bank.bin").read_bytes()
    assert sha(pack)==snap["bank_le_u32_sha256"]
    meta,tables=rows_and_graph(pack,snap)
    levels=snap["levels_leaf_first"]
    h,first=Counter(),None
    states={}
    with tempfile.TemporaryDirectory(prefix="eik-dag-",dir=ROOT/".runtime") as td:
        d=Path(td)
        exe=d/("native.dll" if os.name=="nt" else "native.so")
        env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),str(d))
        for name,src in (("probe",HERE/"probe.c"),("verify",HERE/"verify.c"),("reference",REFERENCE)):
            warnings=["-Wall","-Wextra","-Werror","-pedantic-errors"] if name!="reference" else []
            subprocess.run([cc,*flags,*warnings,"-fPIC","-c",str(src),"-o",name+".o"],
                           check=True,cwd=d,env=env,timeout=45)
        subprocess.run([cc,"-shared",*(["-static-libgcc"] if os.name=="nt" else []),
                        "probe.o","verify.o","reference.o","-o",str(exe)],
                       check=True,cwd=d,env=env,timeout=45)
        lib=ct.CDLL(str(exe))

        def bind(name, args):
            f=getattr(lib,name)
            f.argtypes,f.restype=args,U
            return f

        sweep=bind("dag_sweep",[U,U,U,ct.POINTER(U)])
        close=bind("dag_closed",[U,U])
        try:
            for f,name in enumerate(FUNCTIONS):
                p=bind("dag_"+name,[U])
                ref=bind("eik_"+name,[U])
                for sign in (0,SIGN):
                    n=U()
                    bad=sweep(f,PREFIX|sign,SPAN,ct.byref(n))
                    assert bad==0 and n.value==SPAN,(name,hex(bad),n.value)
                    h["whole_bank_c_hits"]+=n.value
                for w in grid[name]:
                    e,lin=model(w,f,meta,tables,levels)
                    res,ref_y=p(w),ref(w)
                    assert res==e and (not res or res==ref_y) and close(f,w)==ref_y
                    if res and lin!=ref_y:
                        h["incorrect_without_dag_correction"]+=1
                        if first is None:
                            first=[name,f"{w:08x}",f"{lin:08x}",f"{ref_y:08x}"]
                    h["grid_real_host_handoffs"]+=not res
                    states[name,w]=(res,ref_y)
        finally:
            if os.name=="nt":
                from _ctypes import FreeLibrary
                FreeLibrary(lib._handle)
    assert first
    (HERE/"bank.bin.gz").write_bytes(gzip.compress(pack,mtime=0))
    return states,{
        "compiler":subprocess.check_output([cc,"--version"],text=True).splitlines()[0],
        "flags":flags,"bank_bin_gzip_sha256":sha((HERE/"bank.bin.gz").read_bytes()),
        "exact_c_sha256":sha(REFERENCE.read_bytes()),"counters":dict(h),
        "grid_functions_and_words":len(states),"first_unguarded_wrong_word":first,
    }


def target(states,old,snap):
    helper, isa=load_helper()
    ir=(HERE/"probe.ll").read_bytes()
    assert sha(ir)==snap["probe_ir_sha256"]
    raw,targets=[],{}
    for a,(_,_,_,emulator) in helper.t.ARCH.items():
        elf,asm=helper.t.target_obj(isa,ir.decode("ascii"),a)
        asm=asm.encode("ascii")
        (HERE/f"probe-{a}.s.gz").write_bytes(gzip.compress(asm,mtime=0))
        data={}
        sizes,rel=None,None
        for f in FUNCTIONS:
            pc,maps,sz,rr=isa.image(elf,"dag_"+f)
            assert sizes in (None,sz) and rel in (None,rr)
            sizes,rel=sz,rr
            can=defaultdict(Counter)
            match=[]
            for (fn,w),(y,ref) in states.items():
                if f!=fn:
                    continue
                v,n=getattr(isa,emulator)(pc,maps,w)
                assert v==y,(a,f,hex(w),hex(v),hex(y))
                can["hit" if v else "outside"][n]+=1
                old_n=None
                if w in old[a,f]:
                    old_y,old_n=old[a,f][w]
                    if y:
                        assert old_y==ref
                        match.append((n,old_n))
                raw.append([a,f,f"{w:08x}",f"{v:08x}",n,old_n])
            data[f]={
                "paths":{k:helper.t.slim_hist(v) for k,v in can.items()},
                "same_word_hits":len(match),"same_word_hit_faster":sum(n<o for n,o in match),
                "same_word_hit_cost":sum(n for n,o in match)/len(match),
                "same_word_50_cost":sum(o for n,o in match)/len(match),
            }
        payload=sum(sizes[n] for n in sizes if n.startswith(".rodata"))
        assert payload==snap["graph_payload_bytes"]+snap["roots_slopes_and_raw_anchors_bytes"]
        targets[a]={"sizes":sizes,"relocations":rel,"elf_sha256":sha(elf),"assembly_sha256":sha(asm),
                    "compressed_assembly_sha256":sha((HERE/f"probe-{a}.s.gz").read_bytes()),"functions":data}
    b=gzip.compress("".join(json.dumps(l,separators=(",",":"))+"\n" for l in raw).encode("ascii"),mtime=0)
    (HERE/"trace.jsonl.gz").write_bytes(b)
    return {
        "scope":"LLVM 20 companion O2 ELF; full raw to exact DAG output or decline marker; no target exact-c",
        "llvm":isa.llvm.llvm_version_info,"baseline_zip_sha256":ARC_SHA,
        "matched_public_50_sha256":REF_SHA,"emulator_sha256":TRACE_SHA,
        "emulator_extensions_sha256":sha(HELPER.read_bytes()),
        "trace_rows":len(raw),"trace_sha256":sha(b),"targets":targets,
    }


def main():
    start=monotonic()
    b=(HERE/"synth.json").read_bytes()
    r=json.loads(b)
    snap=r["measured_bank"]
    assert sha((HERE/"probe.c").read_bytes())==snap["probe_c_sha256"]
    old=old_grid()
    states,host=native(r,{f:grid(f,old) for f in FUNCTIONS},snap)
    t=target(states,old,snap)
    write_json("check.json",{"synth_sha256":sha(b),"driver_sha256":sha(Path(__file__).read_bytes()),
                             "verify_c_sha256":sha((HERE/"verify.c").read_bytes()),"host":host,"target":t,
                             "elapsed_seconds":round(monotonic()-start,3)})
    for k,record in t["targets"].items():
        print(k,record["sizes"],{f:r["paths"] for f,r in record["functions"].items()})
    print(host)


if __name__=="__main__":
    main()
