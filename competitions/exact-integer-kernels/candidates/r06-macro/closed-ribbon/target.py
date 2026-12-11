"""Measure the standalone correction bit from actual companion ELF words."""

import gzip
from hashlib import sha256
import importlib.util
import json
import struct

import llvmlite.binding as llvm

from screen import HERE, M1, M2, columns, lookup_c

TRACER = HERE.parents[1] / "r05-resume/quotient-map/trace.py"


def emit(table, salt, n):
    values = ", ".join(f"i32 {w}" for (w,) in struct.iter_unpack("<I", table))
    array = f"[{len(table)//4} x i32]"
    bits = 32 - (n - 1).bit_length()
    return f"""@table = internal unnamed_addr constant {array} [{values}], section ".rodata", align 4
define dso_local i32 @closed_bit(i32 %key) nounwind {{
  %h0 = xor i32 %key, {salt}
  %h1 = lshr i32 %h0, 16
  %h2 = xor i32 %h0, %h1
  %h3 = mul i32 %h2, {M1}
  %h4 = lshr i32 %h3, 16
  %h = xor i32 %h3, %h4
  %top = lshr i32 %h, {32-bits}
  %index_prod = mul i32 %top, {n}
  %i = lshr i32 %index_prod, {bits}
  %m0 = add i32 %h, %key
  %m1 = lshr i32 %m0, 16
  %m2 = xor i32 %m0, %m1
  %m3 = mul i32 %m2, {M2}
  %m4 = lshr i32 %m3, 16
  %m5 = xor i32 %m3, %m4
  %m = or i32 %m5, 1
  %a = lshr i32 %i, 5
  %s = and i32 %i, 31
  %ptr = getelementptr inbounds {array}, ptr @table, i32 0, i32 %a
  %next = getelementptr inbounds i32, ptr %ptr, i32 1
  %older = load i32, ptr %ptr, align 4
  %newer = load i32, ptr %next, align 4
  %lo = lshr i32 %older, %s
  %inv = sub i32 31, %s
  %twice = shl i32 %newer, 1
  %hi = shl i32 %twice, %inv
  %window = or i32 %lo, %hi
  %p0 = and i32 %window, %m
  %p1 = lshr i32 %p0, 16
  %p2 = xor i32 %p0, %p1
  %p3 = lshr i32 %p2, 8
  %p4 = xor i32 %p2, %p3
  %p5 = lshr i32 %p4, 4
  %p6 = xor i32 %p4, %p5
  %nibble = and i32 %p6, 15
  %v = lshr i32 27030, %nibble
  %out = and i32 %v, 1
  ret i32 %out
}}
"""


def main():
    sha = lambda b: sha256(b).hexdigest()
    assert sha(TRACER.read_bytes()) == "be1bf1d01bd7e237d477ed48516e8caa291603ba90c35a48792a13e781f71421"
    spec = importlib.util.spec_from_file_location("eik_trace", TRACER)
    replay = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(replay)
    r = json.loads((HERE / "receipt.json").read_bytes())
    table, pairs = (HERE / "bits.bin").read_bytes(), (HERE / "pairs.bin.gz").read_bytes()
    assert sha(table) == r["packed_array_sha256"] and sha(pairs) == r["pairs_gzip_sha256"]
    queries = list(struct.iter_unpack("<IB", gzip.decompress(pairs)))
    assert len(queries) == r["lookup"]["queries"]
    salt, n = r["lookup"]["salt"], r["lookup"]["slots"]
    assert sha(lookup_c(table, salt, n).encode("ascii")) == r["native_verified_bit_lookup_source_sha256"]
    grid = dict(queries[::7])
    got = set()
    for k, expect in queries:
        s = columns(k, salt, n)[0] & 31
        key = s, expect
        if key not in got:
            grid[k] = expect
            got.add(key)
    assert len(got) == 64
    ir = emit(table, salt, n)
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    result = {
        "scope": "standalone exact correction bit; no guard, original numerical prefix or output assembly",
        "llvm": llvm.llvm_version_info,
        "ir_sha256": sha(ir.encode("ascii")),
        "table_sha256": sha(table),
        "compared_keys": len(grid),
        "target": {},
    }
    for target, triple, cpu, features, fn in (
        ("rv32im", "riscv32-unknown-none-elf", "generic-rv32", "+m", replay.rv32),
        ("thumbv6m", "thumbv6m-none-eabi", "cortex-m0plus", "", replay.thumb),
    ):
        machine = llvm.Target.from_triple(triple).create_target_machine(
            cpu=cpu, features=features, opt=2, reloc="static", codemodel="small")
        module = llvm.parse_assembly(ir)
        module.triple = triple
        module.data_layout = str(machine.target_data)
        module.verify()
        obj = machine.emit_object(module)
        asm = machine.emit_assembly(module).encode("ascii")
        (HERE / f"lookup-{target}.s").write_bytes(asm)
        pc, maps, sizes, reloc = replay.image(obj, "closed_bit")
        rows = []
        for key, expect in sorted(grid.items()):
            y, count = fn(pc, maps, key)
            assert y == expect, (target, hex(key), y, expect)
            rows.append((key, y, count))
        payload = gzip.compress(b"".join(struct.pack("<III", *q) for q in rows), mtime=0)
        (HERE / f"target-{target}.bin.gz").write_bytes(payload)
        result["target"][target] = {
            "elf_sha256": sha(obj), "assembly_sha256": sha(asm), "trace_sha256": sha(payload),
            "elf_sections": sizes, "relocations": reloc, "instructions": replay.aggregate(rows),
        }
    (HERE / "target.json").write_bytes((json.dumps(result, indent=2) + "\n").encode("ascii"))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
