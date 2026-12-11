"""Prove/cross-check the raw-word shell separately from any mantissa producer."""

from collections import defaultdict
import ctypes as ct
import gzip
import importlib.util
import inspect
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile
from zipfile import ZipFile

import llvmlite.binding as llvm

from make import FN, HERE, HI, LO, N, ROOT, SIGN, W, actual_exponent, generate, sha

HEADER = ROOT / ".runtime/eik-r01/eik.h"
REF = ROOT / ".runtime/eik-r01/template.c"
R05 = HERE.parents[1] / "r05-resume"
TRACER = R05 / "quotient-map/trace.py"
GRID = R05 / "measurement/artifact-48755072668.zip"


def tracer():
    assert sha(TRACER.read_bytes()) == "be1bf1d01bd7e237d477ed48516e8caa291603ba90c35a48792a13e781f71421"
    spec = importlib.util.spec_from_file_location("raw_header_trace", TRACER)
    t = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(t)
    for f, a, b in (
        (t.rv32, "r[1], r[2], r[10] = STOP, STACK, word",
         "r[1], r[2], r[10], r[11] = STOP, STACK, *word"),
        (t.thumb, "r[0], r[13], r[14] = word, STACK, STOP | 1",
         "r[0], r[1], r[13], r[14] = *word, STACK, STOP | 1"),
    ):
        s = inspect.getsource(f)
        assert s.count(a) == 1
        exec(s.replace(a, b, 1), vars(t))
    return t


def companion(doc):
    arrays = []
    for f, rows in doc["banks"].items():
        data = ", ".join(f"i32 {d['table_word']}" for d in rows)
        arrays.append(f'@tab_{f} = internal constant [{len(rows)} x i32] [{data}], section ".rodata.{f}", align 4')
    for f in FN:
        if f == "exp":
            prep = f"""body:
  %sgn = lshr i32 %w, 31
  %neg = ashr i32 %w, 31
  %v = xor i32 %w, %neg
  %offset = mul i32 %sgn, {N}
  %tile = lshr i32 %u, 19
  %idx = add i32 %tile, %offset
"""
        elif f == "sigmoid":
            prep = """body:
  %pos = icmp sge i32 %w, 0
  br i1 %pos, label %positive, label %negative
positive:
  %p = add i32 %mantissa, 1048576000
  ret i32 %p
negative:
  %v = xor i32 %w, -1
  %idx = lshr i32 %u, 19
"""
        else:
            prep = """body:
  %v = add i32 %w, 0
  %idx = lshr i32 %u, 19
"""
        sign = ("%s = and i32 %w, -2147483648\n  %out = or i32 %sum, %s"
                if f == "tanh" else "%out = add i32 %sum, 0")
        arrays.append(f"""
define dso_local i32 @raw_head_{f}(i32 %w, i32 %mantissa) nounwind {{
entry:
  %abs = and i32 %w, 2147483647
  %u = sub i32 %abs, {LO}
  %good = icmp ult i32 %u, {HI-LO}
  br i1 %good, label %body, label %miss
{prep}  %p0 = getelementptr inbounds [{len(doc["banks"][f])} x i32], ptr @tab_{f}, i32 0, i32 %idx
  %row = load i32, ptr %p0, align 4
  %disp = shl i32 %v, 4
  %total = add i32 %disp, %row
  %bias = and i32 %total, -8388608
  %sum = add i32 %bias, %mantissa
  {sign}
  ret i32 %out
miss:
  ret i32 0
}}
""")
    return "\n".join(arrays)


def sample(construct):
    o = (0, 1, 0x007fffff, 0x00800000, 0x3cffffff, HI, HI+1, 0x7f800000, 0x7fc00001)
    grid = {f: {w | s for s in (0, SIGN) for w in o} for f in FN}
    assert sha(GRID.read_bytes()) == "23fca8599904704734047723a341e658d65b3854d9b1a923ad7e14457e43c1df"
    with ZipFile(GRID) as z:
        raw = gzip.decompress(z.read("r05-public-portfolio.jsonl.gz"))
        for line in raw.splitlines():
            t, f, w, _ref, _cost = json.loads(line)
            if t == "rv32im":
                grid[f].add(int(w, 16))
    for f, rows in construct["banks"].items():
        for r in rows:
            w0 = int(r["word0"], 16)
            step = -1 if r["descending"] else 1
            for off in (0, 1, W-2, W-1, r["cut"]-1, r["cut"]):
                if 0 <= off < W:
                    grid[f].add(w0 + off*step)
                    if f != "exp":
                        grid[f].add((w0+off*step)^SIGN)
    return grid


def native(source, grid):
    assert sha(HEADER.read_bytes()) == "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
    assert sha(REF.read_bytes()) == "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"
    flag = ("-std=c11", "-O2", "-ffreestanding", "-fno-builtin", "-Werror",
            "-fsanitize=undefined", "-fsanitize-undefined-trap-on-error")
    with tempfile.TemporaryDirectory(prefix="eik-raw-head-", dir=ROOT/".runtime") as td:
        p = Path(td)
        src = p/"src.c"
        src.write_bytes(source)
        obj = p/("front.dll" if os.name == "nt" else "front.so")
        subprocess.run([os.environ.get("CC", "gcc"), *flag, "-static-libgcc", "-shared",
                        "-include", str(HEADER), str(src), str(REF), "-o", str(obj)],
                       cwd=p, check=True, timeout=90)
        exe = ct.CDLL(str(obj))
        output = {}
        for f, ws in grid.items():
            fast = getattr(exe, "raw_head_"+f)
            ref = getattr(exe, "eik_"+f)
            fast.argtypes, fast.restype = [ct.c_uint32]*2, ct.c_uint32
            ref.argtypes, ref.restype = [ct.c_uint32], ct.c_uint32
            answer = {}
            for w in sorted(ws):
                m = w & (SIGN-1)
                if LO <= m < HI:
                    y = ref(w)
                    e = actual_exponent(f, w)
                    mantissa = (y & (SIGN-1)) - ((e+126) << 23)
                    assert (1<<23) <= mantissa <= (1<<24), (f, hex(w), e, hex(y))
                else:
                    y, mantissa = 0, 0
                actual = fast(w, mantissa)
                assert actual == y, (f, hex(w), hex(actual), hex(y))
                answer[w] = mantissa, y
            output[f] = answer
        if os.name == "nt":
            from _ctypes import FreeLibrary
            FreeLibrary(exe._handle)
    return output


def main():
    src, layout = generate()
    grid = sample(layout)
    exact = native(src, grid)
    (HERE/"layout.json").write_bytes((json.dumps(layout, indent=2)+"\n").encode("ascii"))
    oo = tracer()
    ir = companion(layout)
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    targets = {}
    data = []
    for t, triple, cpu, features, replay in (
        ("rv32im", "riscv32-unknown-none-elf", "generic-rv32", "+m", oo.rv32),
        ("thumbv6m", "thumbv6m-none-eabi", "cortex-m0plus", "", oo.thumb),
    ):
        tm = llvm.Target.from_triple(triple).create_target_machine(
            cpu=cpu, features=features, opt=2, reloc="static", codemodel="small")
        module = llvm.parse_assembly(ir)
        module.triple = triple
        module.data_layout = str(tm.target_data)
        module.verify()
        pb = llvm.create_pass_builder(tm, llvm.create_pipeline_tuning_options(speed_level=2))
        pb.getModulePassManager().run(module, pb)
        module.verify()
        obj = tm.emit_object(module)
        asm = tm.emit_assembly(module).encode("ascii")
        (HERE/f"front-{t}.s").write_bytes(asm)
        result = {}
        for fn in FN:
            start, maps, sizes, reloc = oo.image(obj, "raw_head_"+fn)
            paths = defaultdict(list)
            for w, (mantissa, exp) in exact[fn].items():
                value, count = replay(start, maps, (w, mantissa))
                assert value == exp, (t, fn, hex(w), hex(value), hex(exp))
                key = "negative" if w>>31 else "positive"
                p = key if value else "outside_"+key
                paths[p].append((w, value, count))
                data.append([t, fn, f"{w:08x}", f"{mantissa:08x}", f"{value:08x}", count])
            result[fn] = {k: oo.aggregate(v) for k, v in paths.items()}
        targets[t] = {"elf_sha256": sha(obj), "asm_sha256": sha(asm), "sections": sizes,
                      "relocations": reloc, "counts": result}
    raw = gzip.compress("".join(json.dumps(r)+"\n" for r in data).encode("ascii"), mtime=0)
    (HERE/"front-trace.jsonl.gz").write_bytes(raw)
    r = {
        "scope": "front-end chart and output assembly with ideal mantissa parameter; no mantissa producer",
        "raw_sha256": sha(raw), "source_sha256": sha(src), "ir_sha256": sha(ir.encode("ascii")),
        "target": targets, "llvm": llvm.llvm_version_info, "host_exact_c": sha(REF.read_bytes()),
        "grid": {f: len(w) for f, w in grid.items()},
    }
    (HERE/"receipt.json").write_bytes((json.dumps(r, indent=2)+"\n").encode("ascii"))
    print(json.dumps({t: {fn: {p: (d["n"], d["min"], d["max"]) for p, d in row.items()}
                          for fn, row in x["counts"].items()} for t, x in targets.items()}, indent=2))


if __name__ == "__main__":
    main()
