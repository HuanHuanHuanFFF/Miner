"""Real target instruction words from companion IR; not the official C front end."""

import argparse
import ctypes as ct
import hashlib
import importlib.util
import inspect
import json
import os
from pathlib import Path
import statistics
import subprocess
import tempfile

import llvmlite.binding as llvm

from probe import HEADER, HEADER_SHA, HERE, ROOT, anchors, sha, source

TRACE = HERE.parent/"quotient-map/trace.py"
TRACE_SHA = "be1bf1d01bd7e237d477ed48516e8caa291603ba90c35a48792a13e781f71421"
PARENT = HERE.parents[1]/"r03-90m/analysis/public-champion-50.c"
PARENT_SHA = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"


def tracer():
    assert sha(TRACE) == TRACE_SHA
    spec = importlib.util.spec_from_file_location("eik_trace",TRACE)
    t = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(t)
    rv = inspect.getsource(t.rv32)
    mark = "                assert f == 0\n                w = u * v"
    assert rv.count(mark) == 1
    rv = rv.replace(mark,"""                if f == 0: w = u * v
                elif f == 5: w = u // v if v else MASK
                elif f == 7: w = u % v if v else u
                else: raise ValueError(("unhandled RV32M", f))""")
    thumb = inspect.getsource(t.thumb)
    mark = "        elif h & 0xff00 == 0xb000:"
    assert thumb.count(mark) == 1
    thumb = thumb.replace(mark,"""        elif h & 0xff00 == 0xb200:
            k = h >> 6 & 3
            bits = 8 if k & 1 else 16
            a = r[rs] & ((1 << bits) - 1)
            r[rd] = signed(a, bits) & MASK if k < 2 else a
""" + mark)
    exec(rv+"\n"+thumb,vars(t))
    return t


def companion(rows, info, division):
    b, D = info["residual_bits"], info["D"]
    d = D.bit_length()-1
    g = info["quotient_guard"] if division else info["feedback_guard"]
    values = ", ".join(f"i32 {r}" for r in rows)
    div = f"""
  %divisor = sub i32 {D}, %k
  %steps = udiv i32 %n, %divisor
  %phase = urem i32 %n, %divisor
  %limit = sub i32 %divisor, {2*g}
""" if division else f"""
  %q0 = lshr i32 %n, {d}
  %diff = mul i32 %q0, %k
  %p = add i32 %n, %diff
  %steps = lshr i32 %p, {d}
  %phase = and i32 %p, {D-1}
  %limit = add i32 0, {D-2*g}
"""
    return f"""@table = internal unnamed_addr constant [{len(rows)} x i32] [{values}], section ".rodata", align 4
define dso_local i32 @eik_exp(i32 %w) nounwind {{
entry:
  %u = sub i32 3221225471, %w
  %in = icmp ult i32 %u, 8388608
  br i1 %in, label %lookup, label %outside
lookup:
  %index = lshr i32 %u, {b}
  %adr = getelementptr inbounds [{len(rows)} x i32], ptr @table, i32 0, i32 %index
  %row = load i32, ptr %adr, align 4
  %live = icmp ne i32 %row, 0
  br i1 %live, label %calc, label %defer
calc:
  %t = and i32 %u, {(1<<b)-1}
  %j = lshr i32 %row, 8
  %mant = and i32 %j, 8388607
  %m = or i32 %mant, 8388608
  %mr = add i32 %m, {1<<(22-d)}
  %slope = lshr i32 %mr, {23-d}
  %prod = mul i32 %slope, %t
  %ph = and i32 %row, 255
  %hint = shl i32 %ph, {d-8}
  %n = add i32 %prod, %hint
  %kr = add i32 %t, {1<<(23-d)}
  %k = lshr i32 %kr, {24-d}
{div}
  %delta = sub i32 %phase, {g}
  %safe = icmp ult i32 %delta, %limit
  br i1 %safe, label %done, label %defer
done:
  %base = add i32 %j, 1040187392
  %result = add i32 %base, %steps
  ret i32 %result
defer:
  ret i32 1
outside:
  ret i32 0
}}
"""


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("result",type=Path)
    p.add_argument("--bits",type=int,default=12,choices=[10,11,12,13])
    args = p.parse_args()
    assert sha(HEADER) == HEADER_SHA and sha(PARENT) == PARENT_SHA
    cc = os.environ.get("CC","gcc")
    grid = [0xbf800000-1, 0xc0000000, 0xc0000001, 0x0, 0x80000000, 0x7fc10000]
    rows,info = anchors(args.bits)
    width = 1 << args.bits
    for i in range(len(rows)):
        for r in (0, (i*0xa537 + 0x11f) & (width-1), width-1):
            grid.append(0xbfffffff-((i<<args.bits)+r))
    t = tracer()
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    targets = (
        ("rv32im","riscv32-unknown-none-elf","generic-rv32","+m",t.rv32),
        ("thumbv6m","thumbv6m-none-eabi","cortex-m0plus","",t.thumb),
    )
    result = {"scope":"independent LLVM ELF traces cross-checked against native C; not official scoring",
              "llvm":llvm.llvm_version_info,"tracer_sha256":TRACE_SHA,"bits":args.bits,
              "inputs":len(grid),"modes":{}}
    with tempfile.TemporaryDirectory(prefix="eik-r05-feedback-layout-",dir=ROOT/".runtime") as td:
        tmp=Path(td)
        for division in (True,False):
            k = "div" if division else "feedback"
            c=tmp/"probe.c"
            c.write_text(source(rows,info,division)+"\nuint32_t eik_exp(uint32_t w) { return fq_exp(w); }\n",
                         encoding="ascii",newline="\n")
            path = tmp/(k+".dll" if os.name=="nt" else k+".so")
            subprocess.run([cc,"-shared","-O2","-std=c11","-include",str(HEADER),str(c),"-o",str(path)],check=True)
            native = ct.CDLL(str(path))
            native.eik_exp.argtypes, native.eik_exp.restype = [ct.c_uint32],ct.c_uint32
            refs = [native.eik_exp(w) for w in grid]
            if os.name=="nt":
                import _ctypes
                _ctypes.FreeLibrary(native._handle)
            report = result["modes"][k] = {"compiled_c_sha256":sha(c)}
            ir = companion(rows,info,division)
            for label, triple, cpu, feat, replay in targets:
                target=llvm.Target.from_triple(triple).create_target_machine(
                    cpu=cpu,features=feat,opt=2,reloc="static",codemodel="small")
                m=llvm.parse_assembly(ir)
                m.triple=triple
                m.data_layout=str(target.target_data)
                m.verify()
                asm=target.emit_assembly(m)
                obj=target.emit_object(m)
                report[label] = {"asm_sha256":hashlib.sha256(asm.encode("ascii")).hexdigest(),
                                 "elf_sha256":hashlib.sha256(obj).hexdigest()}
                if division and label=="thumbv6m":
                    assert "__aeabi_uidiv" in asm or "__udivsi3" in asm
                    report[label]["executed"] = False
                    report[label]["reason"] = "division helper, not part of standalone object"
                    continue
                start, maps, sizes, _ = t.image(obj,entry_symbol="eik_exp")
                groups = {"outside":[], "defer":[], "accept":[]}
                for w, expected in zip(grid,refs,strict=True):
                    got, cost = replay(start,maps,w)
                    assert got == expected, (label,k,hex(w),hex(got),hex(expected))
                    groups[("outside","defer")[got] if got<2 else "accept"].append(cost)
                report[label].update(executed=True, sections=sizes,cases={
                    kind:{"n":len(g),"min":min(g),"max":max(g),"mean":statistics.mean(g)}
                    for kind,g in groups.items()
                })
    payload=json.dumps(result,indent=2)+"\n"
    args.result.write_text(payload,encoding="ascii",newline="\n")
    print(payload,end="")


if __name__=="__main__":
    main()
