"""Check the full exp probe and its fallback on native C and dual ISA layouts."""

from collections import defaultdict
import ctypes as ct
from fractions import Fraction as F
import gzip
import importlib.util
import inspect
import json
import os
from pathlib import Path
import subprocess
import tempfile
from time import monotonic
from zipfile import ZipFile

import llvmlite.binding as llvm

from companion import emit
from synth import HERE, HI, LO, ROOT, SIGN, generate, ln_two, sha

R05 = HERE.parents[1]/"r05-resume"
TRACER = R05/"quotient-map/trace.py"
ARC = R05/"measurement/artifact-48755072668.zip"
HEADER, REF = (ROOT/".runtime/eik-r01"/n for n in ("eik.h","template.c"))
WRAP = r"""
uint32_t carry_rank_exp(uint32_t);
uint32_t carry_without_guard(uint32_t);
uint32_t closed_probe(uint32_t w)
{
    uint32_t y = carry_rank_exp(w);
    return y ? y : eik_exp(w);
}
uint32_t sweep(uint32_t a, uint32_t end, uint32_t step, uint32_t *n)
{
    for (uint32_t w = a; w < end; w += step) {
        uint32_t y = carry_rank_exp(w);
        ++n[0];
        if (y) {
            if (y != eik_exp(w)) return w;
            ++n[1];
        }
    }
    return 0;
}
"""


def trace():
    assert sha(TRACER.read_bytes()) == "be1bf1d01bd7e237d477ed48516e8caa291603ba90c35a48792a13e781f71421"
    s = importlib.util.spec_from_file_location("carry_trace", TRACER)
    t = importlib.util.module_from_spec(s)
    s.loader.exec_module(t)
    mark = "                assert f == 0\n                w = u * v"
    rv = inspect.getsource(t.rv32)
    assert rv.count(mark) == 1
    rv = rv.replace(mark, "                assert f in (0, 3)\n"
                    "                w = u * v if f == 0 else (u * v) >> 32")
    mark = "        elif h & 0xff00 == 0xb000:"
    th = inspect.getsource(t.thumb)
    assert th.count(mark) == 1
    th = th.replace(mark, """        elif h & 0xff00 == 0xb200:
            k = h >> 6 & 3
            bits = 8 if k & 1 else 16
            a = r[rs] & ((1 << bits) - 1)
            r[rd] = signed(a, bits) & MASK if k < 2 else a
""" + mark)
    exec(rv, vars(t))
    exec(th, vars(t))
    return t, [sha(x.encode("ascii")) for x in (rv,th)]


def old_grid():
    assert sha(ARC.read_bytes()) == "23fca8599904704734047723a341e658d65b3854d9b1a923ad7e14457e43c1df"
    old = defaultdict(dict)
    with ZipFile(ARC) as a:
        p = a.read("r05-public-portfolio.jsonl.gz")
        meta = json.loads(a.read("r05-public-portfolio.json"))
    assert sha(p)==meta["raw_sha256"]
    assert meta["source_sha256"]["50"] == "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
    for line in gzip.decompress(p).splitlines():
        t,f,w,y,n = json.loads(line)
        if f=="exp":
            old[t][int(w,16)] = (int(y,16),n["50"])
    assert old["rv32im"].keys() == old["thumbv6m"].keys()
    assert len(old["rv32im"]) == 6728
    return old


def exact_magnitude(w):
    return ((w & 0x7fffff) | 0x800000) * F(2)**((w>>23)-150)


def grid(words):
    ws = set(words)
    lnlo,lnhi = ln_two()
    seams = []
    for n in range(1,12):
        a,b = LO,HI-1
        while b-a>1:
            m = (a+b)//2
            if exact_magnitude(m) < n*lnlo:
                a = m
            else:
                assert exact_magnitude(m) > n*lnhi
                b = m
        assert exact_magnitude(a) < n*lnlo < n*lnhi < exact_magnitude(b)
        seams.append([n,f"{a:08x}",f"{b:08x}"])
        ws.update(w|s for s in (0,SIGN) for w in range(a-2,b+3))
    for s in (0,SIGN):
        ws.update(w|s for w in (0,1,0x800000-1,0x800000,LO-1,LO,LO+1,
                               HI-2,HI-1,HI,HI+1,0x7f800000,0x7fc00001,0x7fffffff))
        ws.update(w|s for w in range(LO,HI,8191))
    return sorted(ws),seams


def native(body, words):
    assert sha(HEADER.read_bytes()) == "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
    assert sha(REF.read_bytes()) == "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"
    start = monotonic()
    cc = os.environ.get("CC","gcc")
    flags = ["-std=c11","-O2","-ffreestanding","-fno-builtin","-ftrivial-auto-var-init=zero",
             "-fsanitize=undefined","-fsanitize-undefined-trap-on-error","-static-libgcc","-shared"]
    with tempfile.TemporaryDirectory(prefix="eik-rank-carry-",dir=ROOT/".runtime") as d:
        p = Path(d)
        marker = b"    if ((r & 31u) > 22u)\n        return 0u;\n"
        assert body.count(marker)==1
        f0 = body.index(b"uint32_t carry_rank_exp(uint32_t w)")
        no_guard = body[f0:].replace(b"carry_rank_exp",b"carry_without_guard").replace(marker,b"")
        (p/"diag.c").write_bytes(body+no_guard+WRAP.encode("ascii"))
        lib = p/("diag.dll" if os.name=="nt" else "diag.so")
        subprocess.run([cc,*flags,"-include",str(HEADER),str(p/"diag.c"),str(REF),"-o",str(lib)],
                       cwd=p,check=True,timeout=30)
        g = ct.CDLL(str(lib))
        w32 = ct.c_uint32
        for name in ("carry_rank_exp","carry_without_guard","closed_probe","eik_exp"):
            fn = getattr(g,name)
            fn.argtypes,fn.restype = [w32],w32
        g.sweep.argtypes,g.sweep.restype = [w32,w32,w32,ct.POINTER(w32)],w32
        cases, states, witness = [], {}, None
        try:
            for sign in (0,SIGN):
                for a,b,step in ((LO,HI,521),(0x3f900000,0x3f940000,1)):
                    stat = (w32*2)()
                    first_wrong = g.sweep(a|sign,b|sign,step,stat)
                    assert not first_wrong, hex(first_wrong)
                    cases.append({"start":hex(a|sign),"stop":hex(b|sign),"step":step,
                                  "attempted":stat[0],"returned_exact":stat[1]})
            for w in words:
                y,ref = g.carry_rank_exp(w),g.eik_exp(w)
                inside = LO<=(w & 0x7fffffff)<HI
                assert (not y or (inside and y==ref)) and g.closed_probe(w)==ref, (hex(w),hex(y),hex(ref))
                states[w]=(y,ref,"hit" if y else ("miss" if inside else "outside"))
                if witness is None and inside and not y:
                    v=g.carry_without_guard(w)
                    if v!=ref:
                        witness={"input":hex(w),"unguarded":hex(v),"exact":hex(ref)}
        finally:
            if os.name=="nt":
                from _ctypes import FreeLibrary
                FreeLibrary(g._handle)
        assert witness
    return states, {
        "source_sha256":sha(body),"compiler":subprocess.check_output([cc,"--version"],text=True).splitlines()[0],
        "flags":flags,"reference_sha256":sha(REF.read_bytes()),"ranges":cases,
        "closed_development_grid_words":len(words),
        "real_exact_c_handoffs_on_closed_grid":sum(not x[0] for x in states.values()),
        "unguarded_witness":witness,"seconds":round(monotonic()-start,3),
    }


def target(rows, states, old):
    t,digests = trace()
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    res, ret = {}, []
    for k,triple,cpu,fs,replay in (
        ("rv32im","riscv32-unknown-none-elf","generic-rv32","+m",t.rv32),
        ("thumbv6m","thumbv6m-none-eabi","cortex-m0plus","",t.thumb),
    ):
        ir = emit(rows,k=="rv32im")
        tm = llvm.Target.from_triple(triple).create_target_machine(cpu=cpu, features=fs, opt=2,
                                                                    reloc="static",codemodel="small")
        m = llvm.parse_assembly(ir)
        m.triple,m.data_layout = triple,str(tm.target_data)
        m.verify()
        pb = llvm.create_pass_builder(tm,llvm.create_pipeline_tuning_options(speed_level=2))
        pb.getModulePassManager().run(m,pb)
        m.verify()
        elm,asm = tm.emit_object(m),tm.emit_assembly(m).encode("ascii")
        (HERE/f"probe-{k}.s").write_bytes(asm)
        pc,maps,sizes,rel = t.image(elm,"carry_rank_exp")
        costs=defaultdict(list)
        matches = []
        for w,(y,ref,route) in states.items():
            v,n = replay(pc,maps,w)
            assert v==y,(k,hex(w),hex(v),hex(y))
            costs[route].append((w,y,n))
            b=None
            if w in old[k]:
                old_ref,b = old[k][w]
                assert old_ref==ref
                if route!="outside":
                    matches.append((route,n,b))
            ret.append([k,f"{w:08x}",f"{v:08x}",n,b,route])
        hit = [(n,b) for r,n,b in matches if r=="hit"]
        res[k] = {
            "ir_sha256":sha(ir.encode("ascii")),"elf_sha256":sha(elm),"asm_sha256":sha(asm),
            "sections":sizes,"relocations":rel,
            "path_summary":{r:t.aggregate(a) for r,a in costs.items()},
            "same_word_development_pairs":len(matches),"paired_hits":len(hit),
            "probe_hit_mean":sum(n for n,b in hit)/len(hit),"old_paired_hit_mean":sum(b for n,b in hit)/len(hit),
            "hits_faster":sum(n<b for n,b in hit),
            "paired_complete_old_mean":sum(b for r,n,b in matches)/len(matches),
            "paired_probe_plus_old_on_miss_no_transition_cost":sum(
                n+(b if r=="miss" else 0) for r,n,b in matches)/len(matches),
        }
    packed = gzip.compress("".join(json.dumps(x)+"\n" for x in ret).encode("ascii"),mtime=0)
    (HERE/"target.jsonl.gz").write_bytes(packed)
    return {"target":res,"trace_sha256":sha(packed),"emulator_functions_sha256":digests,
            "llvm":llvm.llvm_version_info,
            "scope":"companion module + target O2; optimistic RV32IM MULHU, compiled C11 split product for native and mirrored M0+; exact-c host fallback only"}


def save(name,data):
    (HERE/name).write_bytes((json.dumps(data,indent=2)+"\n").encode("ascii"))


def main():
    rows,body,cert = generate()
    assert (HERE/"generated.c").read_bytes()==body
    assert json.loads((HERE/"synth.json").read_bytes())==cert
    old = old_grid()
    words,seams = grid(old["rv32im"])
    states,host = native(body,words)
    save("host.json",{**host,"ln2_seam_brackets_positive_word_index":seams})
    data = target(rows,states,old)
    save("target.json",{**data,"source_sha256":sha(body),"archive_sha256":sha(ARC.read_bytes())})
    print(json.dumps(data,indent=2))


if __name__=="__main__":
    main()
