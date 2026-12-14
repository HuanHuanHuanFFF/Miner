#!/usr/bin/env python3
"""Trace the observed Thumbv6-M assembly for the unsigned and quadratic exp probes."""
from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
from collections import defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
ASM_DIR = ROOT / "competitions" / "exact-integer-kernels" / "candidates" / "r03-90m" / "analysis" / "assembly"
CORPUS_DEFAULT = HERE / "corpus" / "seed-666230-fresh"
UNSIGNED_C = ROOT / ".runtime" / "eik-r03-exp" / "fused-unsigned.c"
QUADRATIC_C = ROOT / ".runtime" / "eik-r02-exp" / "quadratic.c"
BIN_DIR = ROOT / ".runtime" / "eik-r03-thumbtrace"
MASK32 = 0xFFFFFFFF
SIGN32 = 0x80000000
TABLE_BASES = {"A": 0x10000000, "P": 0x20000000, "rows": 0x30000000}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_c_tables(unsigned_source: Path, quadratic_source: Path):
    unsigned = unsigned_source.read_text(encoding="utf-8")
    quadratic = quadratic_source.read_text(encoding="utf-8")

    def u32_array(text: str, name: str, count: int) -> list[int]:
        m = re.search(
            rf"static\s+const\s+uint32_t\s+{re.escape(name)}\s*\[{count}\]\s*=\s*\{{(.*?)\}};",
            text,
            re.S,
        )
        if not m:
            raise ValueError(f"cannot find C table {name}[{count}]")
        words = [int(x) for x in re.findall(r"\b([0-9]+)u\b", m.group(1))]
        if len(words) != count:
            raise ValueError(f"{name}: expected {count} values, found {len(words)}")
        return words

    a = u32_array(unsigned, "eik_r03_fu_a", 4096)
    p = u32_array(unsigned, "eik_r03_fu_p", 4096)

    row_match = re.search(
        r"static\s+const\s+struct\s+eik_r02_exp_row\s+eik_r02_exp_rows\s*\[512\]\s*=\s*\{(.*?)\};",
        quadratic,
        re.S,
    )
    if not row_match:
        raise ValueError("cannot find C table eik_r02_exp_rows[512]")
    rows = [
        tuple(int(v, 16) for v in values)
        for values in re.findall(
            r"\{\s*0x([0-9a-fA-F]+)u,\s*0x([0-9a-fA-F]+)u,\s*0x([0-9a-fA-F]+)u\s*\}",
            row_match.group(1),
        )
    ]
    if len(rows) != 512:
        raise ValueError(f"rows: expected 512 triples, found {len(rows)}")
    return {"A": a, "P": p, "rows": [word for row in rows for word in row]}


def parse_assembly(path: Path):
    instructions: list[tuple[str, str, int]] = []
    labels: dict[str, int] = {}
    literal_text: dict[str, str] = {}
    pending_literal: str | None = None

    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        s = line.strip()
        if not s:
            continue
        if s.endswith(":"):
            label = s[:-1]
            labels[label] = len(instructions)
            pending_literal = label if label.startswith(".LCPI") else None
            continue
        if s.startswith(".long"):
            if pending_literal is not None:
                literal_text[pending_literal] = s.split(None, 1)[1].strip()
            pending_literal = None
            continue
        if s.startswith("."):
            pending_literal = None
            continue
        match = re.match(r"([A-Za-z][A-Za-z0-9]*)\s*(.*)$", s)
        if not match:
            raise ValueError(f"{path}:{line_no}: cannot parse assembly line {s!r}")
        instructions.append((match.group(1).lower(), match.group(2).strip(), line_no))
        pending_literal = None

    literals: dict[str, int] = {}
    for label, raw in literal_text.items():
        raw = raw.removesuffix("u")
        if raw in TABLE_BASES:
            literals[label] = TABLE_BASES[raw]
        else:
            literals[label] = int(raw, 0)
    return instructions, labels, literals


def split_operands(text: str) -> list[str]:
    parts, current, depth = [], [], 0
    for ch in text:
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append("".join(current).strip())
            current = []
        else:
            current.append(ch)
    if current:
        parts.append("".join(current).strip())
    return parts


def parse_imm_or_reg(text: str, regs: list[int]) -> int:
    text = text.strip()
    if text.startswith("#"):
        return int(text[1:], 0)
    if re.fullmatch(r"r[0-7]", text):
        return regs[int(text[1:])]
    raise ValueError(f"unsupported operand {text!r}")


def parse_reg(text: str) -> int:
    text = text.strip()
    if not re.fullmatch(r"r[0-7]", text):
        raise ValueError(f"unsupported register {text!r}")
    return int(text[1:])


def set_nz(flags: dict[str, int], value: int):
    value &= MASK32
    flags["N"] = int(bool(value & SIGN32))
    flags["Z"] = int(value == 0)


def add_flags(flags: dict[str, int], x: int, y: int, result: int):
    total = x + y
    flags["C"] = int(total > MASK32)
    flags["V"] = int(bool((~(x ^ y) & (x ^ result) & SIGN32)))
    set_nz(flags, result)


def sub_flags(flags: dict[str, int], x: int, y: int, result: int):
    flags["C"] = int(x >= y)
    flags["V"] = int(bool(((x ^ y) & (x ^ result) & SIGN32)))
    set_nz(flags, result)


def load_word(address: int, tables: dict[str, list[int]]) -> int:
    address &= MASK32
    for name, base in TABLE_BASES.items():
        table = tables[name]
        byte_len = len(table) * 4
        if base <= address < base + byte_len and (address - base) % 4 == 0:
            return table[(address - base) // 4]
    raise ValueError(f"unmapped word load 0x{address:08x}")


def run_assembly(asm, word: int, tables: dict[str, list[int]]) -> tuple[int, int]:
    instructions, labels, literals = asm
    regs = [0] * 8
    regs[0] = word & MASK32
    flags = {"N": 0, "Z": 0, "C": 0, "V": 0}
    pc = labels.get("fusedu", labels.get("exp_cell_quadratic", 0))
    count = 0
    while 0 <= pc < len(instructions):
        op, args_text, line_no = instructions[pc]
        pc += 1
        count += 1
        args = split_operands(args_text)

        if op == "push":
            continue
        if op == "pop":
            return regs[0] & MASK32, count
        if op == "b":
            pc = labels[args[0]]
            continue
        if op in ("bne", "beq", "blo", "bls", "bhi", "bpl"):
            take = {
                "bne": flags["Z"] == 0,
                "beq": flags["Z"] == 1,
                "blo": flags["C"] == 0,
                "bls": flags["C"] == 0 or flags["Z"] == 1,
                "bhi": flags["C"] == 1 and flags["Z"] == 0,
                "bpl": flags["N"] == 0,
            }[op]
            if take:
                pc = labels[args[0]]
            continue
        if op in ("ldr", "ldrb"):
            rd = parse_reg(args[0])
            if args[1].startswith("["):
                inside = args[1][1:-1]
                mem_args = split_operands(inside)
                base = regs[parse_reg(mem_args[0])]
                offset = parse_imm_or_reg(mem_args[1], regs) if len(mem_args) > 1 else 0
                address = (base + offset) & MASK32
                if op == "ldrb":
                    regs[rd] = load_word(address & ~3, tables) >> (8 * (address & 3)) & 0xFF
                else:
                    regs[rd] = load_word(address, tables)
            else:
                regs[rd] = literals[args[1]]
            continue
        if op in ("mov", "movs"):
            rd = parse_reg(args[0])
            regs[rd] = parse_imm_or_reg(args[1], regs) & MASK32
            if op == "movs":
                set_nz(flags, regs[rd])
            continue
        if op == "uxtb":
            rd, rm = parse_reg(args[0]), parse_reg(args[1])
            regs[rd] = regs[rm] & 0xFF
            continue
        if op in ("adds", "subs"):
            rd = parse_reg(args[0])
            if len(args) == 2:
                x, y = regs[rd], parse_imm_or_reg(args[1], regs)
            elif len(args) == 3:
                x, y = regs[parse_reg(args[1])], parse_imm_or_reg(args[2], regs)
            else:
                raise ValueError(f"line {line_no}: bad {op} operand count")
            raw = x + y if op == "adds" else x - y
            result = raw & MASK32
            regs[rd] = result
            (add_flags if op == "adds" else sub_flags)(flags, x, y, result)
            continue
        if op == "rsbs":
            rd, rn = parse_reg(args[0]), parse_reg(args[1])
            y = parse_imm_or_reg(args[2], regs)
            x = y
            subtrahend = regs[rn]
            result = (x - subtrahend) & MASK32
            regs[rd] = result
            sub_flags(flags, x, subtrahend, result)
            continue
        if op == "cmp":
            x = regs[parse_reg(args[0])]
            y = parse_imm_or_reg(args[1], regs)
            sub_flags(flags, x, y, (x - y) & MASK32)
            continue
        if op in ("ands", "eors", "bics"):
            rd = parse_reg(args[0])
            lhs, rhs = regs[rd], parse_imm_or_reg(args[1], regs)
            result = lhs & rhs if op == "ands" else lhs ^ rhs if op == "eors" else lhs & ~rhs
            regs[rd] = result & MASK32
            set_nz(flags, result)
            continue
        if op == "muls":
            rd = parse_reg(args[0])
            regs[rd] = (regs[rd] * regs[parse_reg(args[1])]) & MASK32
            set_nz(flags, regs[rd])
            continue
        if op in ("lsls", "lsrs"):
            rd = parse_reg(args[0])
            if len(args) == 2:
                value = regs[rd]
                amount = regs[parse_reg(args[1])]
            else:
                value = regs[parse_reg(args[1])]
                amount = parse_imm_or_reg(args[2], regs)
            if amount < 0:
                raise ValueError(f"line {line_no}: negative {op} shift {amount}")
            if op == "lsls":
                if amount == 0:
                    result = value
                elif amount < 32:
                    flags["C"] = (value >> (32 - amount)) & 1
                    result = (value << amount) & MASK32
                elif amount == 32:
                    flags["C"] = value & 1
                    result = 0
                else:
                    flags["C"] = 0
                    result = 0
            else:
                if amount == 0:
                    result = value
                elif amount < 32:
                    flags["C"] = (value >> (amount - 1)) & 1
                    result = value >> amount
                elif amount == 32:
                    flags["C"] = (value >> 31) & 1
                    result = 0
                else:
                    flags["C"] = 0
                    result = 0
            regs[rd] = result
            set_nz(flags, result)
            continue

        raise ValueError(f"line {line_no}: unsupported instruction {op} {args_text}")
    raise ValueError("assembly path left the function without a return")


def percentile(values: list[int], q: float) -> int:
    ordered = sorted(values)
    return ordered[max(0, min(len(ordered) - 1, math.ceil(q * len(ordered)) - 1))]


def load_c_library(source: Path, name: str, compiler: str) -> tuple[ctypes.CDLL, Path]:
    BIN_DIR.mkdir(parents=True, exist_ok=True)
    suffix = ".dll" if os.name == "nt" else ".so"
    library = BIN_DIR / f"{name}{suffix}"
    command = [compiler, "-std=c11", "-O2", "-shared", "-include", "stdint.h"]
    if os.name != "nt":
        command.append("-fPIC")
    command += ["-Wl,--export-all-symbols", str(source), "-o", str(library)]
    proc = subprocess.run(command, capture_output=True, text=True)
    if proc.returncode:
        raise RuntimeError(f"C build failed for {source}: {proc.stderr[-2000:]}")
    lib = ctypes.CDLL(str(library))
    lib.probe_exp.argtypes = [ctypes.c_uint32]
    lib.probe_exp.restype = ctypes.c_uint32
    return lib, library


def read_corpus(corpus: Path):
    grouped: dict[str, list[int]] = defaultdict(list)
    for line in (corpus / "input-sets.jsonl").read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if row["function"] == "exp":
            grouped[row["set"]].append(int(row["word"], 16))
    grouped["target_sample"] = [
        int(json.loads(line)["word"], 16)
        for line in (corpus / "target-sample.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    return grouped


def trace_kernel(name: str, asm, tables, library, groups, trace_file):
    summary = {}
    cfunc = library.probe_exp
    for group, words in groups.items():
        counts, fallbacks, mismatches = [], 0, []
        for index, word in enumerate(words):
            asm_out, retired = run_assembly(asm, word, tables)
            c_out = int(cfunc(word))
            counts.append(retired)
            fallbacks += int(c_out == 0)
            if asm_out != c_out and len(mismatches) < 8:
                mismatches.append({"word": f"{word:08x}", "asm": f"{asm_out:08x}", "c": f"{c_out:08x}"})
            trace_file.write(json.dumps({
                "kernel": name,
                "group": group,
                "index": index,
                "word": f"{word:08x}",
                "retired_thumb_instructions": retired,
                "asm_return": f"{asm_out:08x}",
                "compiled_c_return": f"{c_out:08x}",
            }, separators=(",", ":")) + "\n")
        summary[group] = {
            "inputs": len(words),
            "c_fallback_sentinel_count": fallbacks,
            "c_crosscheck_mismatches": mismatches,
            "instruction_min": min(counts),
            "instruction_mean": sum(counts) / len(counts),
            "instruction_p50": percentile(counts, 0.50),
            "instruction_p90": percentile(counts, 0.90),
            "instruction_p99": percentile(counts, 0.99),
            "instruction_max": max(counts),
            "instruction_histogram": {str(k): counts.count(k) for k in sorted(set(counts))},
        }
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, default=CORPUS_DEFAULT)
    parser.add_argument("--out", type=Path, default=HERE / "traces" / "seed-666230-thumbv6m")
    args = parser.parse_args()
    corpus, out = args.corpus.resolve(), args.out.resolve()
    if out.exists():
        raise SystemExit(f"output already exists: {out}")
    if not (corpus / "manifest.json").is_file():
        raise SystemExit(f"missing corpus manifest: {corpus}")
    corpus_manifest = json.loads((corpus / "manifest.json").read_text(encoding="utf-8"))
    if corpus_manifest["seed"] != 666230 or corpus_manifest["hard_mode"] != "fresh":
        raise SystemExit("this trace packet is pinned to fresh exp corpus seed 666230")

    compiler = shutil.which("gcc")
    if not compiler:
        raise SystemExit("gcc is required to compile the C output crosscheck; no package is installed")
    tables = parse_c_tables(UNSIGNED_C, QUADRATIC_C)
    unsigned_asm = parse_assembly(ASM_DIR / "unsigned-thumbv6m.s")
    quadratic_asm = parse_assembly(ASM_DIR / "quadratic-thumbv6m.s")
    unsigned_lib, unsigned_bin = load_c_library(UNSIGNED_C, "unsigned_probe", compiler)
    quadratic_lib, quadratic_bin = load_c_library(QUADRATIC_C, "quadratic_probe", compiler)
    groups = read_corpus(corpus)
    out.mkdir(parents=True)
    trace_path = out / "trace.jsonl"
    with trace_path.open("w", encoding="utf-8", newline="\n") as trace:
        summary = {
            "unsigned": trace_kernel("unsigned", unsigned_asm, tables, unsigned_lib, groups, trace),
            "quadratic": trace_kernel("quadratic", quadratic_asm, tables, quadratic_lib, groups, trace),
        }
    report = {
        "schema": "eik-thumbv6m-assembly-trace-1",
        "status": "interpreted assembly; crosschecked against compiled C outputs",
        "corpus": str(corpus),
        "corpus_inputs_sha256": corpus_manifest["inputs_sha256"],
        "seed": corpus_manifest["seed"],
        "hard_pool_source": corpus_manifest["hard_pool_source"],
        "assembly": {
            "unsigned": {"path": str(ASM_DIR / "unsigned-thumbv6m.s"), "sha256": sha256(ASM_DIR / "unsigned-thumbv6m.s")},
            "quadratic": {"path": str(ASM_DIR / "quadratic-thumbv6m.s"), "sha256": sha256(ASM_DIR / "quadratic-thumbv6m.s")},
        },
        "compiled_c": {
            "unsigned": {"path": str(UNSIGNED_C), "sha256": sha256(UNSIGNED_C), "binary": str(unsigned_bin), "binary_sha256": sha256(unsigned_bin)},
            "quadratic": {"path": str(QUADRATIC_C), "sha256": sha256(QUADRATIC_C), "binary": str(quadratic_bin), "binary_sha256": sha256(quadratic_bin)},
        },
        "trace_jsonl": {"file": trace_path.name, "sha256": sha256(trace_path)},
        "instruction_model": "one retired instruction per executed mnemonic; branch taken/not-taken both count one; literal and table loads count as one ldr; no cycle or flash wait-state model",
        "scope": "fast-path function only; return value 0 is the candidate fallback sentinel; incumbent fallback costs are excluded",
        "kernels": summary,
    }
    report_path = out / "summary.json"
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "out": str(out),
        "trace_sha256": report["trace_jsonl"]["sha256"],
        "unsigned_groups": summary["unsigned"],
        "quadratic_groups": summary["quadratic"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
