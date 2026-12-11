"""Experimental RV32IM/M0+ retired counts (companion LLVM IR, not the official runner)."""

import argparse
import ctypes as ct
import gzip
from hashlib import sha256
import importlib.util
import inspect
import json
import os
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZipFile

import llvmlite.binding as llvm

from synth import HERE, ROOT, anchors, cubic, generate

R05 = HERE.parents[1] / "r05-resume"
ARC = R05 / "measurement/artifact-48762547013.zip"
TRACER = R05 / "quotient-map/trace.py"


def tracer():
    assert sha256(TRACER.read_bytes()).hexdigest() == "be1bf1d01bd7e237d477ed48516e8caa291603ba90c35a48792a13e781f71421"
    spec = importlib.util.spec_from_file_location("quotient_trace", TRACER)
    t = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(t)
    src = inspect.getsource(t.thumb)
    marker = "        elif h & 0xff00 == 0xb000:"
    assert src.count(marker) == 1
    exec(src.replace(marker, """        elif h & 0xff00 == 0xb200:
            k = h >> 6 & 3
            bits = 8 if k & 1 else 16
            a = r[rs] & ((1 << bits) - 1)
            r[rd] = signed(a, bits) & MASK if k < 2 else a
""" + marker), vars(t))
    return t


def companion():
    rows, cub = anchors(), cubic()
    record = "{i32,i32}"
    dims = f"[{len(rows)} x {record}]"
    data = ",\n ".join(f"{record} {{i32 {w}, i32 {p}}}" for w, p in rows)
    low = ", ".join(f"i8 {b}" for b in cub)
    return f"""@rows = internal unnamed_addr constant {dims} [
 {data}
], section ".rodata.rows", align 4
@cubic = internal unnamed_addr constant [128 x i8] [{low}], section ".rodata.cubic", align 1

define dso_local i32 @exp_triangle_probe(i32 %w) nounwind {{
entry:
  %mag = and i32 %w, 2147483647
  %rel = sub i32 %mag, 1056964608
  %in = icmp ult i32 %rel, 33554432
  br i1 %in, label %calc, label %fail
calc:
  %ma = and i32 %mag, 8388607
  %man = or i32 %ma, 8388608
  %ex = lshr i32 %mag, 23
  %sh = sub i32 %ex, 126
  %a = shl i32 %man, %sh
  %sgn = ashr i32 %w, 31
  %af = xor i32 %a, %sgn
  %ord = sub i32 %af, %sgn
  %z = add i32 %ord, 134217728
  %idx = lshr i32 %z, 17
  %u = and i32 %z, 131071
  %v = lshr i32 %u, 2
  %v2 = mul i32 %v, %v
  %c2 = lshr i32 %v2, 14
  %cu = lshr i32 %u, 10
  %cp = getelementptr inbounds [128 x i8], ptr @cubic, i32 0, i32 %cu
  %c8 = load i8, ptr %cp, align 1
  %c3 = zext i8 %c8 to i32
  %lin = shl i32 %u, 7
  %tail = add i32 %c2, %c3
  %t = add i32 %lin, %tail
  %row = getelementptr inbounds {dims}, ptr @rows, i32 0, i32 %idx, i32 0
  %phasep = getelementptr inbounds {dims}, ptr @rows, i32 0, i32 %idx, i32 1
  %base = load i32, ptr %row, align 4
  %phase = load i32, ptr %phasep, align 4
  %mt = and i32 %base, 8388607
  %m = or i32 %mt, 8388608
  %mh = lshr i32 %m, 12
  %ml = and i32 %m, 4095
  %th = lshr i32 %t, 12
  %tl = and i32 %t, 4095
  %ph = mul i32 %mh, %th
  %cr0 = mul i32 %mh, %tl
  %cr1 = mul i32 %ml, %th
  %crossp = add i32 %cr0, %cr1
  %crossq = lshr i32 %crossp, 12
  %p = add i32 %ph, %crossq
  %pb = add i32 %p, 64
  %r = add i32 %pb, %phase
  %span = sub i32 16777216, %m
  %limit = shl i32 %span, 7
  %cross = icmp uge i32 %r, %limit
  br i1 %cross, label %upper, label %lower
upper:
  %su = sub i32 %r, %limit
  %s = add i32 %su, 64
  %sd = and i32 %s, 255
  %ssafe = icmp ule i32 %sd, 242
  br i1 %ssafe, label %upper_done, label %fail
upper_done:
  %ub = or i32 %base, 8388607
  %ubase = add i32 %ub, 1
  %uq = lshr i32 %s, 8
  %uy = add i32 %ubase, %uq
  ret i32 %uy
lower:
  %rd = and i32 %r, 127
  %rsafe = icmp ule i32 %rd, 114
  br i1 %rsafe, label %lower_done, label %fail
lower_done:
  %q = lshr i32 %r, 7
  %y = add i32 %base, %q
  ret i32 %y
fail:
  ret i32 0
}}
"""


def base_calls():
    assert sha256(ARC.read_bytes()).hexdigest() == "afbbc984892b216edc5cbed46bb5ecb50228f97b14aeea25028e30b74a7dc461"
    controls = {}
    with ZipFile(ARC) as z:
        for line in gzip.decompress(z.read("r05-exp-hot-trace.jsonl.gz")).splitlines():
            target, label, sign, e, group, w, y, n, *_ = json.loads(line)
            if label == "base" and group == "normal_center" and -1 <= e <= 2:
                controls.setdefault(target, {})[int(w, 16)] = (int(y, 16), n)
    assert controls.keys() == {"rv32im", "thumbv6m"}
    assert controls["rv32im"].keys() == controls["thumbv6m"].keys()
    return controls


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("result", type=Path)
    args = p.parse_args()
    cc = os.environ.get("CC", "gcc")
    header = ROOT / ".runtime/eik-r01/eik.h"
    assert sha256(header.read_bytes()).hexdigest() == "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
    t = tracer()
    controls = base_calls()
    probes = set(controls["rv32im"])
    for s in (0, 1 << 31):
        for e in (-1, 0, 1, 2):
            a = s + ((127 + e) << 23)
            probes.update(a + j for j in range(0, 1 << 23, 8179))
            probes.update([a - 1, a + (1 << 23) - 1, a + (1 << 23)])
    probes.update([0, 0x80000000, 0x7f800000, 0xff800000, 0x7fc00000])

    ir = companion()
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    results, all_calls = {}, []
    with tempfile.TemporaryDirectory(prefix="eik-r06-exp-layout-", dir=ROOT / ".runtime") as td:
        wd = Path(td)
        src = wd / "generated.c"
        info = generate(src)
        dll = wd / ("probe.dll" if os.name == "nt" else "probe.so")
        subprocess.run([cc, "-std=c11", "-O2", "-static-libgcc", "-shared", "-include", str(header),
                        str(src), "-o", str(dll)], cwd=wd, check=True, timeout=30)
        native = ct.CDLL(str(dll))
        native.exp_triangle_probe.argtypes = [ct.c_uint32]
        native.exp_triangle_probe.restype = ct.c_uint32
        values = {w: native.exp_triangle_probe(w) for w in probes}
        if os.name == "nt":
            from _ctypes import FreeLibrary
            FreeLibrary(native._handle)

        for key, triple, cpu, feat, replay in (
            ("rv32im", "riscv32-unknown-none-elf", "generic-rv32", "+m", t.rv32),
            ("thumbv6m", "thumbv6m-none-eabi", "cortex-m0plus", "", t.thumb),
        ):
            backend = llvm.Target.from_triple(triple).create_target_machine(
                cpu=cpu, features=feat, opt=2, reloc="static", codemodel="small")
            module = llvm.parse_assembly(ir)
            module.triple = triple
            module.data_layout = str(backend.target_data)
            module.verify()
            obj = backend.emit_object(module)
            asm = (args.result.parent / f"probe-{key}.s")
            asm.write_bytes(backend.emit_assembly(module).encode("ascii"))
            start, mappings, sizes, reloc = t.image(obj, "exp_triangle_probe")
            calls = []
            group = controls[key]
            for w, y in sorted(values.items()):
                got, cost = replay(start, mappings, w)
                assert got == y, (key, hex(w), hex(got), hex(y))
                comparison = group.get(w)
                if comparison and y:
                    assert comparison[0] == y, (key, hex(w), comparison, hex(y))
                calls.append((w, y, cost))
                all_calls.append([key, f"{w:08x}", f"{y:08x}", cost, comparison[1] if comparison else None])
            paired = [(w, y, n, group[w][1]) for w, y, n in calls if w in group]
            hit = [p for p in paired if p[1]]
            assert paired and hit
            results[key] = {
                "elf_sha256": sha256(obj).hexdigest(), "asm_sha256": sha256(asm.read_bytes()).hexdigest(),
                "sections": sizes, "relocations": reloc, "grid_n": len(calls),
                "grid_accepted": t.aggregate([c for c in calls if c[1]]),
                "paired_n": len(paired), "paired_hit_n": len(hit),
                "paired_hit_probe_mean": sum(n for _, _, n, _ in hit) / len(hit),
                "paired_hit_base_mean": sum(b for _, _, _, b in hit) / len(hit),
                "paired_accepted_strictly_faster": sum(n < b for _, _, n, b in hit),
                "free_per_word_selector_saved_fraction": (
                    sum(max(0, b - n) for _, _, n, b in hit) / sum(b for _, _, _, b in paired)),
            }
    raw = gzip.compress("".join(json.dumps(row) + "\n" for row in all_calls).encode("ascii"), mtime=0)
    rawpath = args.result.with_suffix(".jsonl.gz")
    rawpath.write_bytes(raw)
    report = {
        "scope": "same word developer-grid attribution: pinned #50 counts vs LLVM companion; not a pinned candidate comparison",
        "source": info, "llvm": llvm.llvm_version_info, "companion_ir_sha256": sha256(ir.encode("ascii")).hexdigest(),
        "raw_gzip_sha256": sha256(raw).hexdigest(), "targets": results,
    }
    args.result.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
