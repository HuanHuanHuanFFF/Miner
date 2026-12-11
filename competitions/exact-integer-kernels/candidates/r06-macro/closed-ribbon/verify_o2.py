"""Recheck both original companion IR measurements with LLVM's module O2 pipeline."""

import gzip
from hashlib import sha256
import importlib.util
import json
import statistics
import struct
import sys
from pathlib import Path

import llvmlite.binding as llvm

from screen import HERE


def import_target(name, path):
    try:
        sys.path.insert(0, str(path.parent))
        spec = importlib.util.spec_from_file_location(name, path)
        target = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(target)
        return target
    finally:
        sys.path.pop(0)


def run():
    triangle = HERE.parent / "exp-triangular"
    tri = import_target("triangle_cost", triangle / "target.py")
    rb = import_target("ribbon_cost", HERE / "target.py")
    tracer = tri.tracer()
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    q = json.loads((HERE / "receipt.json").read_bytes())["lookup"]
    tri_rows = {k: [] for k in ("rv32im", "thumbv6m")}
    for raw in gzip.decompress((triangle / "target.jsonl.gz").read_bytes()).splitlines():
        k, w, y, steps, base = json.loads(raw)
        tri_rows[k].append((int(w, 16), int(y, 16), steps, base))
    data = {}
    for name, ir, entry in (
        ("triangle", tri.companion(), "exp_triangle_probe"),
        ("ribbon", rb.emit((HERE / "bits.bin").read_bytes(), q["salt"], q["slots"]), "closed_bit"),
    ):
        data[name] = {}
        for key, triple, cpu, features, replay in (
            ("rv32im", "riscv32-unknown-none-elf", "generic-rv32", "+m", tracer.rv32),
            ("thumbv6m", "thumbv6m-none-eabi", "cortex-m0plus", "", tracer.thumb),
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
            start, maps, sizes, _ = tracer.image(obj, entry)
            old = (tri_rows[key] if name == "triangle" else [
                (w, y, n, None) for w, y, n in struct.iter_unpack(
                    "<III", gzip.decompress((HERE / f"target-{key}.bin.gz").read_bytes()))
            ])
            rows = []
            for w, expect, old_cost, base in old:
                got, new_cost = replay(start, maps, w)
                assert got == expect, (name, key, hex(w), got, expect)
                if expect or name == "ribbon":
                    rows.append((old_cost, new_cost, base))
            data[name][key] = {
                "outputs_unchanged": len(old),
                "included_calls": len(rows),
                "backend_o2_mean": statistics.mean(c[0] for c in rows),
                "ir_and_backend_o2_mean": statistics.mean(c[1] for c in rows),
                "new_range": [min(c[1] for c in rows), max(c[1] for c in rows)],
                "opt_paired_beat_base": sum(c[1] < c[2] for c in rows if c[2] is not None),
                "own_elf_sha256": sha256(obj).hexdigest(),
                "own_sections": sizes,
            }
    return data


if __name__ == "__main__":
    Path(sys.argv[1]).write_bytes((json.dumps(run(), indent=2) + "\n").encode("ascii"))
