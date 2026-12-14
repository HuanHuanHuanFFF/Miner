"""ELF instruction proxy for isolated central kernels; no scoring inputs."""

import argparse
from collections import Counter
import ctypes
import gzip
import importlib.util
import json
import sys
import types

import llvmlite.binding as llvm

from body import ERR, HI, LO, Q, get_rows, old_rows
from cert import HERE, digest

sys.path.insert(0, str(HERE.parent))
from targets import CONFIG, TRACE, hist

spec = importlib.util.spec_from_file_location("check_short", HERE/"check-short.py")
host = importlib.util.module_from_spec(spec)
spec.loader.exec_module(host)

NAMES = ["st_old_body", "st_body"]


def ir(new, old, phase_err=None):
    def table(name, rows):
        k = len(rows[0])
        dims = f"[128 x [{k} x i32]]"
        vals = ", ".join(f"[{k} x i32] ["+", ".join(f"i32 {x}" for x in r)+"]" for r in rows)
        return f"@{name} = internal constant {dims} [{vals}], align 4"

    gate = """
  %mag = and i32 %w, 2147483647
  %o = sub i32 %mag, 1065353216
  %j = lshr i32 %o, 16
  %go = icmp ult i32 %j, 128
  br i1 %go, label %row, label %outside
outside:
  ret i32 0
row:
"""
    text = table("st_new",new)+"\n"+table("st_old",old)+f"""
define dso_local i32 @st_body(i32 %w) nounwind {{
entry:
{gate}
  %bp = getelementptr inbounds [128 x [2 x i32]], ptr @st_new, i32 0, i32 %j, i32 0
  %sp = getelementptr inbounds [128 x [2 x i32]], ptr @st_new, i32 0, i32 %j, i32 1
  %v = load i32, ptr %bp, align 4
  %s = load i32, ptr %sp, align 4
  %live = icmp ne i32 %s, 0
  br i1 %live, label %calc, label %reject
calc:
  %u0 = and i32 %o, 65535
  %f = sub i32 %u0, 32768
  %a0 = and i32 %s, 65535
  %a1 = and i32 %s, 65536
  %a = sub i32 %a0, %a1
  %b = lshr i32 %s, 17
  %cp = mul i32 %f, %b
  %cb = add i32 %cp, 2147745792
  %cq = lshr i32 %cb, 19
  %c = sub i32 %cq, 4096
  %d = sub i32 %a, %c
  %p = mul i32 %f, %d
  %v0 = and i32 %v, 255
  %vp = shl i32 %v0, 9
  %u1 = add i32 %vp, 2147483648
  %u = add i32 %u1, %p
  %z = sub i32 %u, {ERR}
  %ph = and i32 %z, 131071
  %safe = icmp ult i32 %ph, {Q-2*ERR}
  br i1 %safe, label %hit, label %reject
reject:
  ret i32 1
hit:
  %sign = and i32 %w, 2147483648
  %base = or i32 %sign, 1056948224
  %whole = lshr i32 %v, 8
  %high = add i32 %base, %whole
  %lamu = lshr i32 %s, 16
  %lam = and i32 %lamu, 1
  %mask = sub i32 0, %lam
  %extra = and i32 %f, %mask
  %rank = lshr i32 %u, 17
  %y0 = add i32 %rank, %high
  %y = add i32 %y0, %extra
  ret i32 %y
}}
define dso_local i32 @st_old_body(i32 %w) nounwind {{
entry:
{gate}
  %qp = getelementptr inbounds [128 x [4 x i32]], ptr @st_old, i32 0, i32 %j, i32 0
  %vp = getelementptr inbounds [128 x [4 x i32]], ptr @st_old, i32 0, i32 %j, i32 1
  %pp = getelementptr inbounds [128 x [4 x i32]], ptr @st_old, i32 0, i32 %j, i32 2
  %q = load i32, ptr %qp, align 4
  %v = load i32, ptr %vp, align 4
  %p = load i32, ptr %pp, align 4
  %f = and i32 %o, 65535
  %q8 = and i32 %q, 255
  %q8f = mul i32 %q8, %f
  %bp = sub i32 %p, %q8f
  %b = lshr i32 %bp, 15
  %bf = mul i32 %b, %f
  %mp = sub i32 %q, %bf
  %m = lshr i32 %mp, 15
  %mf = mul i32 %m, %f
  %c = lshr i32 %mf, 15
  %p16 = and i32 %p, 65535
  %pf = mul i32 %p16, %f
  %y0 = add i32 %v, %pf
  %y = add i32 %y0, %c
  %phase = and i32 %y, 508
  %safe = icmp ne i32 %phase, 0
  br i1 %safe, label %hit, label %reject
reject:
  ret i32 1
hit:
  %rank = lshr i32 %y, 9
  %sign = and i32 %w, 2147483648
  %base = or i32 %sign, 1056964608
  %result = add i32 %base, %rank
  ret i32 %result
}}
"""
    if phase_err is None:
        return text
    start, legacy = (text.index("define dso_local i32 @"+n) for n in ("st_body", "st_old_body"))
    fast = f"""define dso_local i32 @st_body(i32 %w) nounwind {{
entry:
  %we = lshr i32 %w, 23
  %e = and i32 %we, 255
  %go = icmp eq i32 %e, 127
  br i1 %go, label %row, label %outside
outside:
  ret i32 0
row:
  %hi = lshr i32 %w, 16
  %j = and i32 %hi, 127
  %bp = getelementptr inbounds [128 x [2 x i32]], ptr @st_new, i32 0, i32 %j, i32 0
  %sp = getelementptr inbounds [128 x [2 x i32]], ptr @st_new, i32 0, i32 %j, i32 1
  %v = load i32, ptr %bp, align 4
  %s = load i32, ptr %sp, align 4
  %a0 = and i32 %w, 65535
  %a1 = sub i32 %a0, 32768
  %j1 = lshr i32 %s, 28
  %f = sub i32 %a1, %j1
  %b1 = lshr i32 %s, 17
  %b = and i32 %b1, 2047
  %cp = mul i32 %b, %f
  %ca = add i32 %cp, 2147549184
  %cq = lshr i32 %ca, 17
  %c = sub i32 %cq, 16384
  %d = and i32 %s, 131071
  %k = sub i32 %d, %c
  %px = mul i32 %f, %k
  %vp0 = and i32 %v, 255
  %vp = shl i32 %vp0, 9
  %p = add i32 %px, %vp
  %pl = sub i32 %p, {phase_err}
  %pr = and i32 %pl, 131071
  %accept = icmp ult i32 %pr, {Q-2*phase_err}
  br i1 %accept, label %hit, label %pending
pending:
  ret i32 1
hit:
  %sign = and i32 %w, 2147483648
  %base = or i32 %sign, 1056964608
  %whole = lshr i32 %v, 8
  %q = lshr i32 %p, 17
  %fneg = lshr i32 %f, 31
  %fix = shl i32 %fneg, 15
  %y0 = add i32 %base, %whole
  %y1 = add i32 %y0, %q
  %y = sub i32 %y1, %fix
  ret i32 %y
}}
"""
    return text[:start]+fast+text[legacy:]


def isa_local():
    src = TRACE.read_text(encoding="utf-8")
    # Same base strict interpreter; Thumb extensions needed by these leaves.
    loc = "        elif h & 0xf800 == 0x4800:"
    rules = """        elif h & 0xff00 == 0xb200:
            k = h >> 6 & 3
            bits = (16, 8, 16, 8)[k]
            a = r[rs] & ((1 << bits) - 1)
            r[rd] = (signed(a, bits) & MASK) if k < 2 else a
        elif h & 0xf000 == 0xc000:
            base = (h >> 8) & 7
            regs = [ridx for ridx in range(8) if h & (1 << ridx)]
            assert regs and base not in regs
            addr = r[base]
            for ridx in regs:
                if h & 0x0800:
                    r[ridx] = mem.read(addr, 4)
                else:
                    mem.write(addr, 4, r[ridx])
                addr += 4
            r[base] = addr
"""
    assert src.count(loc) == 1
    mod = types.ModuleType("st_isa")
    exec(compile(src.replace(loc, rules+loc), str(TRACE), "exec"), mod.__dict__)
    return mod


def llvm_build(text, triple, cpu, features):
    module = llvm.parse_assembly(text)
    tm = llvm.Target.from_triple(triple).create_target_machine(
        cpu=cpu, features=features, opt=2, reloc="static", codemodel="small")
    module.triple, module.data_layout = triple, str(tm.target_data)
    module.verify()
    pb = llvm.create_pass_builder(tm, llvm.create_pipeline_tuning_options(speed_level=2))
    pb.getModulePassManager().run(module, pb)
    return tm.emit_object(module), tm.emit_assembly(module)


def compare(elf, target, grid, expect, isa):
    rows = []
    conf = CONFIG[target]
    call = getattr(isa, conf[-1])
    mems = [isa.image(elf, name) for name in NAMES]
    sizes = mems[0][2]
    when = {nm: {"hit":Counter(), "pending":Counter(), "outside":Counter()} for nm in NAMES}
    both_old, both_new = Counter(), Counter()
    new_only, old_only = 0, 0
    for w in grid:
        result = []
        for name, (p, m, _, _) in zip(NAMES, mems):
            y, n = call(p, m, w)
            if y != expect[name](w):
                raise ArithmeticError((target, name, hex(w), hex(y), hex(expect[name](w))))
            lane = ("hit" if y > 1 else "pending" if y == 1 else "outside")
            when[name][lane][n] += 1
            result.append((y,n))
        (a,m), (b,n) = result
        if a > 1 and b > 1:
            assert a == b
            both_old[m] += 1
            both_new[n] += 1
        old_only += (a > 1 and b == 1)
        new_only += (a == 1 and b > 1)
        rows.append([target, f"{w:08x}", f"{a:08x}",m, f"{b:08x}",n])
    old_avg, new_avg = hist(both_old), hist(both_new)
    return {"sections_combined_probe": sizes, "elf_sha256": digest(elf),
            "per_kernel": {key:{lane:hist(c) for lane,c in group.items()} for key,group in when.items()},
            "both_certified": {"old": old_avg, "new": new_avg,
                "nominal_instruction_saving_fraction": 1-new_avg["mean"]/old_avg["mean"]},
            "new_only":new_only, "old_only":old_only}, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", action="store_true")
    phase = parser.parse_args().phase
    info = json.loads((HERE/"body-build.json").read_text())
    a, b = HERE/"body.c", HERE/"body-legacy.c"
    new, err = get_rows()[0], None
    suffix = "-phase" if phase else ""
    if phase:
        from phase import PHASE_ERR, choices
        a = HERE/"body-phase.c"
        new, err = choices()[0], PHASE_ERR
        info["source_sha256"] = json.loads((HERE/"body-phase-build.json").read_text())["source_sha256"]
    assert digest(a.read_bytes()) == info["source_sha256"]
    assert digest(b.read_bytes()) == info["legacy_typed_probe_sha256"]
    text = ir(new, old_rows(), err)
    isa = isa_local()
    grid = [w|s for s in (0, 1<<31) for b0 in range(LO, HI, 2048)
            for w in (b0, b0+991, b0+2047)]
    grid += [0, LO-1, HI, 0x80000000, 0xffc00001, 0x7f800000]
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    with host.work_area() as (work, env):
        dylib = work/("bodies.dll" if sys.platform == "win32" else "bodies.so")
        host.run([host.CC, *host.CF, *host.TRAP, "-shared", str(a), str(b), "-o", str(dylib)], work, env)
        lib = ctypes.CDLL(str(dylib))
        native = {name:getattr(lib,name) for name in NAMES}
        for f in native.values():
            f.argtypes, f.restype = [ctypes.c_uint32], ctypes.c_uint32
        targets, all_rows = {}, []
        try:
            for tag, (triple,cpu,features,_,_) in CONFIG.items():
                elf, asm = llvm_build(text, triple,cpu,features)
                row, seen = compare(elf,tag,grid,native,isa)
                all_rows.extend(seen)
                targets[tag] = row
                (HERE/f"body{suffix}-{tag}.s").write_text(asm, encoding="ascii", newline="\n")
        finally:
            if sys.platform == "win32":
                import _ctypes
                _ctypes.FreeLibrary(lib._handle)
    raw = b"".join(json.dumps(r,separators=(",",":")).encode("ascii")+b"\n" for r in all_rows)
    (HERE/f"body{suffix}-trace.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    report = {
        "seed":None, "llvm":llvm.llvm_version_info,
        "scope":"companion IR compiled to actual ELF; counts entry through sentinel/answer, no refinement; not pinned C or official scoring",
        "dev_grid":"three offsets per 2048 residual words, both signs and six outside words",
        "n_grid_per_target":len(grid), "uncompressed_trace_sha256":digest(raw),
        "source_sha256":{"st_body":info["source_sha256"], "st_old_body":info["legacy_typed_probe_sha256"]},
        "ir_sha256":digest(text.encode("ascii")), "interpreter_base_sha256":digest(TRACE.read_bytes()),
        "result":targets,
    }
    output = json.dumps(report,indent=2)+"\n"
    (HERE/f"body{suffix}-layout.json").write_text(output,encoding="ascii",newline="\n")
    print(output,end="")


if __name__ == "__main__":
    main()
