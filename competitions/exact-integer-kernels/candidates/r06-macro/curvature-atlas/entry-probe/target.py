"""Count the full atlas dataflow on companion LLVM ELF; it is not a C frontend."""

from collections import Counter
import gzip
import importlib.util
import inspect
import json

import llvmlite.binding as llvm

from check import ARC_HASH, BASE_HASH, R05, build_host, controls, exact_grid, grid_hash, write_json
from synth import HERE, atlas, digest, generate, model

TRACER = R05 / "quotient-map/trace.py"
TRACER_HASH = "be1bf1d01bd7e237d477ed48516e8caa291603ba90c35a48792a13e781f71421"
BASE_SIZES = {"rv32im": 18960, "thumbv6m": 20500}


def tracer():
    assert digest(TRACER.read_bytes()) == TRACER_HASH
    spec = importlib.util.spec_from_file_location("archived_trace", TRACER)
    t = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(t)
    src = inspect.getsource(t.thumb)
    mark = "        elif h & 0xff00 == 0xb000:"
    assert src.count(mark) == 1
    ext = """        elif h & 0xff00 == 0xb200:
            k = h >> 6 & 3
            bits = 8 if k & 1 else 16
            a = r[rs] & ((1 << bits) - 1)
            r[rd] = signed(a, bits) & MASK if k < 2 else a
"""
    src = src.replace(mark, ext + mark)
    exec(src, vars(t))
    return t, digest(src.encode("ascii"))


def companion(a):
    directory, rows, cubic, *_ = a
    ty = "{i32,i32,i32,i32}"
    nd, nr, nc = len(directory), len(rows), len(cubic)
    d = ", ".join(f"i32 {x}" for x in directory)
    r = ",\n ".join(f"{ty} {{{','.join('i32 '+str(x) for x in row)}}}" for row in rows)
    c = ", ".join(f"i8 {x}" for x in cubic)
    return f"""@directory = internal unnamed_addr constant [{nd} x i32] [{d}], section ".rodata.directory", align 4
@tiles = internal unnamed_addr constant [{nr} x {ty}] [
 {r}
], section ".rodata.tiles", align 4
@cubic = internal unnamed_addr constant [{nc} x i8] [{c}], section ".rodata.cubic", align 1

; On reject return the original input as a marker: argument restored and
; frame torn down. No target baseline or exact-c is linked into this ELF.
define dso_local i32 @atlas_handoff(i32 %w) nounwind {{
entry:
  %rawex = lshr i32 %w, 23
  %ex = and i32 %rawex, 255
  %e = sub i32 %ex, 124
  %inside = icmp ult i32 %e, 6
  br i1 %inside, label %loc, label %miss
loc:
  %sign = lshr i32 %w, 31
  %sgnmask = sub i32 0, %sign
  %f = and i32 %w, 8388607
  %m = or i32 %f, 8388608
  %q = shl i32 %m, %e
  %oq = xor i32 %q, %sgnmask
  %b0 = lshr i32 %q, 18
  %sb = shl i32 %sign, 11
  %b = or i32 %b0, %sb
  %bi = getelementptr inbounds [{nd} x i32], ptr @directory, i32 0, i32 %b
  %ctl0 = load i32, ptr %bi, align 4
  %d = and i32 %oq, 262143
  %ctrl_sum = add i32 %ctl0, %d
  %k = lshr i32 %ctrl_sum, 18
  %cp = getelementptr inbounds [{nr} x {ty}], ptr @tiles, i32 0, i32 %k, i32 3
  %ctl = load i32, ptr %cp, align 4
  %hole = icmp eq i32 %ctl, 0
  br i1 %hole, label %miss, label %affine
affine:
  %op = getelementptr inbounds [{nr} x {ty}], ptr @tiles, i32 0, i32 %k, i32 0
  %bp = getelementptr inbounds [{nr} x {ty}], ptr @tiles, i32 0, i32 %k, i32 1
  %kp = getelementptr inbounds [{nr} x {ty}], ptr @tiles, i32 0, i32 %k, i32 2
  %origin = load i32, ptr %op, align 4
  %base = load i32, ptr %bp, align 4
  %c = load i32, ptr %kp, align 4
  %du = sub i32 %oq, %origin
  %u = lshr i32 %du, %e
  %ch = lshr i32 %c, 13
  %cl = and i32 %c, 8191
  %ah = mul i32 %u, %ch
  %al = mul i32 %u, %cl
  %als = lshr i32 %al, 13
  %ad = add i32 %ah, %als
  %adb = add i32 %ad, 16
  %inc = lshr i32 %adb, 5
  %sraw = lshr i32 %ctl, 19
  %s = and i32 %sraw, 3
  %r = and i32 %ctl, 524287
  %us = lshr i32 %u, %s
  %p = mul i32 %us, %r
  %t0 = lshr i32 %p, 15
  %t1 = add i32 %t0, 1
  %t = lshr i32 %t1, 1
  %comp = sub i32 65536, %t
  %bowl0 = mul i32 %t, %comp
  %bowl1 = add i32 %bowl0, 32768
  %bowl = lshr i32 %bowl1, 16
  %ci = lshr i32 %t, 10
  %cptr = getelementptr inbounds [{nc} x i8], ptr @cubic, i32 0, i32 %ci
  %c8 = load i8, ptr %cptr, align 1
  %cq = zext i8 %c8 to i32
  %ba = add i32 %base, %inc
  %bad = sub i32 %ba, %bowl
  %z = add i32 %bad, %cq
  %d0 = sub i32 %z, 8
  %rem = and i32 %d0, 255
  %safe = icmp ule i32 %rem, 240
  br i1 %safe, label %hit, label %miss
hit:
  %expo = and i32 %ctl, 2139095040
  %frac = lshr i32 %z, 8
  %y = add i32 %expo, %frac
  ret i32 %y
miss:
  ret i32 %w
}}
"""


def metrics(paired):
    hit = [row for row in paired if row[1] == "hit"]
    miss = [row for row in paired if row[1] != "hit"]
    # A hard-to-beat comparison for this executable: dispatch free, use
    # #50 on *any* slower accepted word as well as all rejects, charge no bytes.
    total = sum(row[3] for row in paired)
    saved = sum(max(0, b - n) for _, _, n, b in hit)
    spliced = sum(n for _, _, n, _ in paired) + sum(b for _, _, _, b in miss)
    first_faster = next((f"{w:08x}" for w, _, n, b in hit if n < b), None)
    return {
        "paired_words": len(paired), "accepted": len(hit), "rejected": len(miss),
        "accepted_atlas_mean": sum(n for _, _, n, _ in hit) / len(hit) if hit else None,
        "accepted_baseline_mean": sum(b for _, _, _, b in hit) / len(hit) if hit else None,
        "accepted_atlas_strictly_faster_count": sum(n < b for _, _, n, b in hit),
        "first_strictly_faster_word": first_faster,
        "baseline_mean_all": total / len(paired),
        "optimistic_handoff_plus_archived_baseline_mean": spliced / len(paired),
        "free_oracle_saved_fraction": saved / total,
        "free_oracle_saved_retired_instructions": saved,
    }


def main():
    a = atlas()
    src, synthesis = generate(a)
    controls_by_target, archived_trace_hash = controls()
    grid = exact_grid(a, 8179, controls_by_target["rv32im"])
    t, model_thumb_hash = tracer()
    states = {w: model(w, a) for w in grid}
    with build_host(src) as h:
        exact = {}
        for w, (expected, route, _) in states.items():
            exact[w] = h.eik_exp(w)
            assert h.atlas_probe(w) == expected
            assert h.atlas_entry(w) == exact[w] and (route != "hit" or expected == exact[w])
    ir = companion(a)
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    targets, raw_rows = {}, []
    for name, triple, cpu, features, replay in (
        ("rv32im", "riscv32-unknown-none-elf", "generic-rv32", "+m,-c", t.rv32),
        ("thumbv6m", "thumbv6m-none-eabi", "cortex-m0plus", "", t.thumb),
    ):
        tm = llvm.Target.from_triple(triple).create_target_machine(
            cpu=cpu, features=features, opt=2, reloc="static", codemodel="small")
        mod = llvm.parse_assembly(ir)
        mod.triple = triple
        mod.data_layout = str(tm.target_data)
        mod.verify()
        pto = llvm.create_pipeline_tuning_options(speed_level=2)
        pb = llvm.create_pass_builder(tm, pto)
        pb.getModulePassManager().run(mod, pb)
        mod.verify()
        obj = tm.emit_object(mod)
        asm = tm.emit_assembly(mod).encode("ascii")
        start, mem, sections, relocs = t.image(obj, "atlas_handoff")
        archived = controls_by_target[name]
        calls_by_route = {}
        paired_scope, paired_all, paired_triangular = [], [], []
        for w, (expect, route, carry) in states.items():
            y, n = replay(start, mem, w)
            assert y == (expect if route == "hit" else w), (name, hex(w), hex(y), route)
            if route == "hit":
                assert y == exact[w]
            calls_by_route.setdefault(route, []).append((w, y, n))
            base = None
            if w in archived:
                old_y, base, _ = archived[w]
                assert old_y == exact[w]
                pair = (w, route, n, base)
                paired_all.append(pair)
                if route != "scope":
                    paired_scope.append(pair)
                if 0x3f000000 <= (w & 0x7fffffff) < 0x41000000:
                    paired_triangular.append(pair)
            raw_rows.append([name, f"{w:08x}", route, carry, f"{y:08x}", f"{exact[w]:08x}", n, base])
        assert [len(paired_scope), len(paired_triangular), len(paired_all)] == [384, 256, 1088]
        bytes_used = sum(sections.values())
        targets[name] = {
            "triple": triple, "cpu": cpu, "features": features,
            "elf_sha256": digest(obj), "assembly_sha256": digest(asm), "relocations": relocs,
            "sections": sections, "local_code_table_bytes": bytes_used,
            "archived_50_full_entry_code_table_bytes": BASE_SIZES[name],
            "table_plus_archived_50_lower_bound_no_new_code": synthesis["table_bytes"] + BASE_SIZES[name],
            "grid_routes": {route: t.aggregate(calls) for route, calls in calls_by_route.items()},
            "paired_atlas_scope": metrics(paired_scope),
            "paired_previous_triangle_scope": metrics(paired_triangular),
            "paired_all_developer_words": metrics(paired_all),
        }
        (HERE / f"atlas-{name}.s").write_bytes(asm)
    raw = gzip.compress(("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in raw_rows)).encode("ascii"),
                        mtime=0)
    (HERE / "target.jsonl.gz").write_bytes(raw)
    report = {
        "scope": "real companion ELF instructions to success or ABI-ready return marker; not official C toolchain or whole-entry acceptance",
        "fallback_model": "GCC C calls fixed exact-c; target splice adds archived #50 for a reject, suppresses any extra jump/link, does not execute that binary in the same call",
        "raw_row_fields": ["target", "word", "route", "locator_carry", "elf_result_or_input_marker",
                           "exact_c_result", "atlas_retired", "archived_50_retired_or_null"],
        "generated_c_sha256": synthesis["generated_source_sha256"],
        "llvm": llvm.llvm_version_info, "opt": "O2 module and O2 target machine",
        "companion_ir_sha256": digest(ir.encode("ascii")), "tracer_sha256": TRACER_HASH,
        "thumb_trace_function_with_extend_sha256": model_thumb_hash,
        "archived_50_source_sha256": BASE_HASH, "archived_zip_sha256": ARC_HASH,
        "archived_development_trace_gzip_sha256": archived_trace_hash,
        "zero_output_mismatches_between_c_python_elf_accepted_exact": True,
        "grid": "stride 8179 in both signs and each binade, edges and archived development words (only)",
        "grid_n": len(grid), "grid_u32le_sha256": grid_hash(grid),
        "locator_carries_by_route": dict(Counter(route for _, route, c in states.values() if c)),
        "raw_target_trace_gzip_sha256": digest(raw), "targets": targets,
    }
    write_json(HERE / "target.json", report)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
