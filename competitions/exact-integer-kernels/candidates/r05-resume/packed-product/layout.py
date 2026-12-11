"""Lower the audited C expression to LLVM IR and emit local instruction layouts.

No pinned Clang C frontend is available in this slice. These are LLVM backend
layouts of explicit IR (not official C compiler output or emulator counts).
Pass --clang PATH to additionally compile the actual C with an installed Clang.
"""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

import llvmlite.binding as llvm

DIR = Path(__file__).resolve().parent
TARGETS = {
    "rv32im": ("riscv32-unknown-elf", "generic-rv32", "+m,-c"),
    "thumbv6m": ("thumbv6m-none-eabi", "cortex-m0plus", ""),
}
BODY = """define i32 @eik_exp(i32 %w) nounwind {
entry:
  %d = sub i32 %w, 3212836864
  %j = lshr i32 %d, 13
  %in = icmp ult i32 %j, 1024
  br i1 %in, label %row, label %miss
row:
  %ptr = getelementptr inbounds [1024 x %row], ptr @pp_row, i32 0, i32 %j, i32 0
  %c = load i32, ptr %ptr, align 4
  %wi0 = lshr i32 %w, 4
  %wi = and i32 %wi0, 511
  %wp = getelementptr inbounds [512 x i8], ptr @pp_warp, i32 0, i32 %wi
  %g8 = load i8, ptr %wp, align 1
  %g = zext i8 %g8 to i32
  %w5 = shl i32 %w, 5
  %t = sub i32 %w5, %g
  %wh = lshr i32 %w, 1
  %a = add i32 %w, %wh
  %a20 = shl i32 %a, 20
  %s = and i32 %c, 65535
  %st = mul i32 %s, %t
  %ca = add i32 %c, %a20
  %p = sub i32 %ca, %st
  %r = sub i32 %p, 147456
  %guard = shl i32 %r, 12
  %accept = icmp ult i32 %guard, 3087007744
  br i1 %accept, label %hit, label %miss
hit:
  %bp = getelementptr inbounds [1024 x %row], ptr @pp_row, i32 0, i32 %j, i32 1
  %b = load i32, ptr %bp, align 4
  %m = sub i32 %b, %a
  %q = lshr i32 %p, 20
  %y = add i32 %m, %q
  ret i32 %y
miss:
  ret i32 0
}
"""
CENTER_BODY = """define i32 @eik_exp(i32 %w) nounwind {
entry:
  %d = sub i32 %w, 3212836864
  %j = lshr i32 %d, @B@
  %in = icmp ult i32 %j, @ROWS@
  br i1 %in, label %row, label %miss
row:
  %ptr = getelementptr inbounds [@ROWS@ x i32], ptr @pp_center, i32 0, i32 %j
  %m = load i32, ptr %ptr, align 4
  %nw = xor i32 %w, -1
  %r = and i32 %nw, @MASK@
  %wi = lshr i32 %r, 4
  %wp = getelementptr inbounds [@WARP@ x i8], ptr @pp_warp, i32 0, i32 %wi
  %g8 = load i8, ptr %wp, align 1
  %g = zext i8 %g8 to i32
  %rf = shl i32 %r, @F@
  %t = add i32 %rf, %g
  %mr = add i32 %m, 32768
  %s = lshr i32 %mr, 16
  %l = and i32 %m, 255
  %ph = shl i32 %l, @PS@
  %st = mul i32 %s, %t
  %p = add i32 %st, %ph
  %adj = sub i32 %p, @GUARD@
  %guard = shl i32 %adj, @GS@
  %accept = icmp ult i32 %guard, @CUT@
  br i1 %accept, label %hit, label %miss
hit:
  %expbit = shl i32 %m, 31
  %enc = xor i32 %m, %expbit
  %base = lshr i32 %enc, 8
  %q = lshr i32 %p, @Q@
  %b = add i32 %base, 1040187392
  %y = add i32 %b, %q
  ret i32 %y
miss:
  ret i32 0
}
"""
PHASE_BODY = """define i32 @eik_exp(i32 %w) nounwind {
entry:
  %d = sub i32 %w, 3212836864
  %j = lshr i32 %d, @B@
  %in = icmp ult i32 %j, @ROWS@
  br i1 %in, label %row, label %miss
row:
  %ptr = getelementptr inbounds [@ROWS@ x %row], ptr @pp_row, i32 0, i32 %j, i32 0
  %c = load i32, ptr %ptr, align 4
  %wi0 = lshr i32 %w, 4
  %wi = and i32 %wi0, @WMASK@
  %wp = getelementptr inbounds [@WARP@ x i8], ptr @pp_warp, i32 0, i32 %wi
  %g8 = load i8, ptr %wp, align 1
  %g = zext i8 %g8 to i32
  %wg = add i32 %c, %g
  %sf = shl i32 %w, @F@
  %t = sub i32 %wg, %sf
  %s = lshr i32 %c, 16
  %p = mul i32 %s, %t
  %a = sub i32 %p, @GUARD@
  %guard = shl i32 %a, @GS@
  %accept = icmp ult i32 %guard, @CUT@
  br i1 %accept, label %hit, label %miss
hit:
  %bp = getelementptr inbounds [@ROWS@ x %row], ptr @pp_row, i32 0, i32 %j, i32 1
  %b = load i32, ptr %bp, align 4
  %q = lshr i32 %p, @Q@
  %y = add i32 %b, %q
  ret i32 %y
miss:
  ret i32 0
}
"""


def tables(src):
    g = re.search(r"pp_warp\[512\] = \{([^}]*)\}", src)[1]
    g = [int(x) for x in re.findall(r"\d+", g)]
    rows = [(int(c, 16), int(b, 16))
            for c, b in re.findall(r"\{0x([0-9a-f]+)u, 0x([0-9a-f]+)u\}", src)]
    assert len(g) == 512 and len(rows) == 1024
    return g, rows


def module(src, triple, dl):
    g, rows = tables(src)
    const0 = ", ".join(f"i8 {b}" for b in g)
    const1 = ", ".join(f"%row {{ i32 {c}, i32 {b} }}" for c, b in rows)
    return f"""target triple = "{triple}"
target datalayout = "{dl}"
%row = type {{ i32, i32 }}
@pp_warp = internal constant [512 x i8] [{const0}], align 1
@pp_row = internal constant [1024 x %row] [{const1}], align 4
{BODY}"""


def center_module(src, triple, dl, record):
    from fractions import Fraction

    b, q, f = [record[k] for k in ("row_bits", "output_q", "operand_q")]
    n, gp = 1 << b, int(Fraction(record["guard_ulp"]) * (1 << q))
    subs = {
        "B": b, "ROWS": 1 << (23-b), "MASK": n - 1, "WARP": n >> 4,
        "F": f, "Q": q, "PS": q - 8, "GS": 32 - q,
        "GUARD": f"0x{gp:x}", "CUT": f"0x{((1<<q) - 2*gp) << (32-q):08x}",
    }
    logic = (DIR / "center.in.c").read_text(encoding="ascii").split("@TABLES@")[1]
    assert hashlib.sha256(logic.encode("ascii")).hexdigest() == (
        "97c4365d13f1397f13c7dca199b0a8af2bbb10f5a77c605b586eacfa766eb8d9")
    body = CENTER_BODY
    for var, val in subs.items():
        logic = logic.replace(f"@{var}@", str(val))
        body = body.replace(f"@{var}@", str(int(val, 16) if isinstance(val, str) else val))
    assert src.split("uint32_t eik_exp(", 1)[1] == logic.split("uint32_t eik_exp(", 1)[1]
    gw = re.search(r"pp_warp\[\d+\] = \{([^}]*)\}", src)[1]
    g = [int(x) for x in re.findall(r"\d+", gw)]
    cs = re.search(r"pp_center\[\d+\] = \{([^}]*)\}", src)[1]
    m = [int(x, 16) for x in re.findall(r"0x([0-9a-f]+)u", cs)]
    assert len(g) == subs["WARP"] and len(m) == subs["ROWS"]
    const0 = ", ".join(f"i8 {x}" for x in g)
    const1 = ", ".join(f"i32 {x}" for x in m)
    return f"""target triple = "{triple}"
target datalayout = "{dl}"
@pp_warp = internal constant [{len(g)} x i8] [{const0}], align 1
@pp_center = internal constant [{len(m)} x i32] [{const1}], align 4
{body}"""


def phase_module(src, triple, dl, record):
    from fractions import Fraction

    b, q, f = [record[k] for k in ("row_bits", "output_q", "operand_q")]
    gp = int(Fraction(record["guard_ulp"]) * (1 << q))
    wn = 1 << (b - 4)
    subs = {
        "B": b, "ROWS": 1 << (23-b), "WARP": wn, "WMASK": wn - 1,
        "F": f, "Q": q, "GS": 32-q,
        "GUARD": f"0x{gp:x}", "CUT": f"0x{((1<<q)-2*gp) << (32-q):08x}",
    }
    logic = (DIR / "phase.in.c").read_text(encoding="ascii").split("@TABLES@")[1]
    assert hashlib.sha256(logic.encode("ascii")).hexdigest() == (
        "860f529f261b6af397bc327c1e59c00f4033a16421a928ee46dc144ae52b012f")
    body = PHASE_BODY
    for var, val in subs.items():
        logic = logic.replace(f"@{var}@", str(val))
        body = body.replace(f"@{var}@", str(int(val, 16) if isinstance(val, str) else val))
    assert src.split("uint32_t eik_exp(", 1)[1] == logic.split("uint32_t eik_exp(", 1)[1]
    gw = re.search(r"pp_warp\[\d+\] = \{([^}]*)\}", src)[1]
    g = [int(x) for x in re.findall(r"\d+", gw)]
    rows = [(int(c, 16), int(y, 16))
            for c, y in re.findall(r"\{0x([0-9a-f]+)u, 0x([0-9a-f]+)u\}", src)]
    assert len(g) == wn and len(rows) == subs["ROWS"]
    const0 = ", ".join(f"i8 {v}" for v in g)
    const1 = ", ".join(f"%row {{ i32 {c}, i32 {y} }}" for c, y in rows)
    return f"""target triple = "{triple}"
target datalayout = "{dl}"
%row = type {{ i32, i32 }}
@pp_warp = internal constant [{len(g)} x i8] [{const0}], align 1
@pp_row = internal constant [{len(rows)} x %row] [{const1}], align 4
{body}"""


def function_asm(s):
    body = s.split("eik_exp:", 1)[1].split(".Lfunc_end0:", 1)[0]
    return "eik_exp:" + body


def counts(asm):
    """Count over explicit branch choices in the two-check, no-call layout."""
    ops = []
    labels = {}
    for l in asm.splitlines():
        l = l.strip().split("# %", 1)[0].strip()  # LLVM inline block notes only
        if l.endswith(":"):
            labels[l[:-1]] = len(ops)
        elif re.match(r"^[a-z]", l):
            ops.append(l)
    text = "\n".join(ops)
    # li pseudoinstructions here must each be a single noncompressed op.
    for i in re.findall(r"^li\s+[^,]+,\s*(-?\d+)$", text, re.M):
        assert -2048 <= int(i) < 2048, (text, i)
    branch_regex = r"^(bnez|beqz|bgeu|bltu|bne|beq|bhs|blo|bpl|bmi|bgt|bge)\b"
    assert sum(bool(re.match(branch_regex, op)) for op in ops) == 2, text

    def count(decisions):
        pc = 0
        taken = iter(decisions)
        for steps in range(1, 200):
            inst = ops[pc]
            if inst == "ret" or re.match(r"^bx\s+lr$", inst) or inst.startswith("pop") and "pc}" in inst:
                return steps
            pc += 1
            if re.match(branch_regex, inst):
                dst = inst.split()[-1]
                if next(taken):
                    pc = labels[dst]
            elif re.match(r"^(j|b)\s", inst):
                pc = labels[inst.split()[-1]]
        raise ValueError("layout did not return")

    # Both emitted conditionals branch on rejection.
    return {"hit": count((False, False)), "rounding_miss": count((False, True)),
            "outside": count((True,)), "static_mnemonics": len(ops)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--clang", type=Path)
    p.add_argument("--candidate", choices=("packed_exp", "center-b11", "center-b12",
                                           "phase-b11", "phase-b12"), default="packed_exp")
    args = p.parse_args()
    source = DIR / f"{args.candidate}.c"
    src = source.read_text(encoding="ascii")
    csha = hashlib.sha256(source.read_bytes()).hexdigest()
    prefix = "layout" if args.candidate == "packed_exp" else f"layout-{args.candidate}"
    if args.candidate == "packed_exp":
        # A changed computation must have a new explicit lowering.
        logic = (DIR / "probe.in.c").read_text(encoding="ascii").split("@TABLES@")[1]
        assert src.split("uint32_t eik_exp(", 1)[1] == logic.split("uint32_t eik_exp(", 1)[1]
        assert hashlib.sha256(logic.encode("ascii")).hexdigest() == (
            "056417c7f7ad9688dc85093f7c0d34b22cd264f8991801c7e0dce94da9d702b5")
        make_mod = module
    else:
        record = json.loads(source.with_suffix(".json").read_text(encoding="ascii"))
        assert record["sha256"] == csha
        variant_module = center_module if args.candidate.startswith("center") else phase_module
        make_mod = lambda s, t, dl: variant_module(s, t, dl, record)
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    report = {
        "llvm_version": list(llvm.llvm_version_info),
        "scope": "explicit C-equivalent IR to LLVM layouts; no official compiler/score",
        "c_sha256": csha,
        "code": {},
    }
    for name, (triple, cpu, features) in TARGETS.items():
        tm = llvm.Target.from_triple(triple).create_target_machine(
            cpu=cpu, features=features, reloc="static", opt=2)
        m = llvm.parse_assembly(make_mod(src, triple, str(tm.target_data)))
        m.verify()
        pb = llvm.create_pass_builder(tm, llvm.create_pipeline_tuning_options(speed_level=2))
        pb.getModulePassManager().run(m, pb)
        asm = function_asm(tm.emit_assembly(m))
        file = DIR / f"{prefix}-{name}.s"
        file.write_bytes(asm.encode("ascii"))
        ops = [s.split()[0] for s in asm.splitlines() if re.match(r"\s+[A-Za-z]", s)]
        mul = [op for op in ops if op.startswith("mul")]
        assert len(mul) == 1, (name, mul)
        report["code"][name] = {
            "file": file.name, "sha256": hashlib.sha256(file.read_bytes()).hexdigest(),
            "one_mul": mul[0], **counts(asm),
        }
        if args.clang:
            ccargs = (["-march=rv32im", "-mabi=ilp32"] if name == "rv32im"
                      else ["-mcpu=cortex-m0plus", "-mthumb"])
            header = DIR.parents[4] / ".runtime/eik-r01/eik.h"
            cc = subprocess.check_output([
                str(args.clang.resolve()), f"--target={triple}", *ccargs,
                "-std=c11", "-O2", "-ffreestanding", "-fno-builtin",
                "-ftrivial-auto-var-init=zero", "-fno-unwind-tables",
                "-include", str(header), "-S", str(source), "-o", "-",
            ], text=True, cwd=DIR, timeout=20)
            (DIR / f"clang-{args.candidate}-{name}.s").write_bytes(function_asm(cc).encode("ascii"))
    receipt = json.dumps(report, indent=2) + "\n"
    (DIR / f"{prefix}.json").write_bytes(receipt.encode("ascii"))
    print(receipt, end="")


if __name__ == "__main__":
    main()
