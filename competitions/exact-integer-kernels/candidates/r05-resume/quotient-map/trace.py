"""LLVM 20 companion IR and instruction tracing of the emitted ELF bytes.

Not the contest frontend/runner. The IR mirrors the generated C control flow
and array, and both target objects must return the correct value on the grid.
The test linker and interpreters handle only the instructions/relocs needed
by this leaf; any unsupported encoding aborts the run.
"""

import hashlib
import math
from pathlib import Path
import struct

import llvmlite.binding as llvm


MASK = (1 << 32) - 1
STOP = 0x70000000
STACK = 0x200000
START = 0x3f800000
END = 0x40000000


def companion(report, rows):
    a, b, s = (report[key] for key in ("rank_A", "rank_B", "root"))
    dims = f"[{len(rows)} x [3 x i32]]"
    records = ",\n ".join(f"[3 x i32] [i32 {e}, i32 {l}, i32 {r}]" for e, l, r in rows)
    return f"""
@rows = internal unnamed_addr constant {dims} [
 {records}
], align 4

define dso_local i32 @quotient_sigmoid(i32 %x) {{
entry:
  %ex = lshr i32 %x, 23
  %ok = icmp eq i32 %ex, 127
  br i1 %ok, label %loop, label %miss
miss:
  ret i32 -1
loop:
  %lo = phi i32 [{a}, %entry], [%middle, %right], [%lo, %left]
  %hi = phi i32 [{b}, %entry], [%hi, %right], [%middle, %left]
  %s = phi i32 [{s}, %entry], [%rs, %right], [%ls, %left]
  %k = phi i32 [23, %entry], [%kn, %right], [%kn, %left]
  %d = sub i32 %hi, %lo
  %terminal = icmp slt i32 %s, 0
  br i1 %terminal, label %end, label %walk
walk:
  %row = getelementptr inbounds {dims}, ptr @rows, i32 0, i32 %s, i32 0
  %err = load i32, ptr %row, align 4
  %half = lshr i32 %d, 1
  %t = add i32 %lo, %half
  %middle = add i32 %t, %err
  %kn = sub i32 %k, 1
  %shift = lshr i32 %x, %kn
  %bit = trunc i32 %shift to i1
  br i1 %bit, label %right, label %left
right:
  %rptr = getelementptr inbounds i32, ptr %row, i32 2
  %rs = load i32, ptr %rptr, align 4
  br label %loop
left:
  %lptr = getelementptr inbounds i32, ptr %row, i32 1
  %ls = load i32, ptr %lptr, align 4
  br label %loop
end:
  %one = shl i32 1, %k
  %mask = add i32 %one, -1
  %u = and i32 %x, %mask
  %prod = mul i32 %d, %u
  %phase = and i32 %s, 2147483647
  %num = add i32 %prod, %phase
  %q = lshr i32 %num, %k
  %y = add i32 %q, %lo
  ret i32 %y
}}
"""


def signed(x, bits=32):
    return x - (1 << bits) if x >> (bits - 1) else x


def image(obj, entry_symbol="quotient_sigmoid"):
    """Place the ELF32 alloc sections and apply text relocations, no host execution."""
    assert obj[:6] == b"\x7fELF\x01\x01"
    head = struct.unpack_from("<16sHHIIIIIHHHHHH", obj)
    _, typ, machine, _, _, _, shoff, _, _, _, _, shlen, nsh, shstr = head
    assert typ == 1 and machine in (40, 243) and shlen == 40
    sh = [struct.unpack_from("<10I", obj, shoff + i * shlen) for i in range(nsh)]

    def raw(i):
        return obj[sh[i][4]:sh[i][4] + sh[i][5]]

    labels = raw(shstr)

    def cz(s, p):
        return s[p:s.index(0, p)].decode("ascii")

    names = [cz(labels, hdr[0]) for hdr in sh]
    symidx = names.index(".symtab")
    strings = raw(sh[symidx][6])
    syms = list(struct.iter_unpack("<IIIBBH", raw(symidx)))
    text_idx = names.index(".text")
    text = bytearray(raw(text_idx))
    start, bases, maps, sizes = None, {}, {}, {}
    pos = 0x1000
    for i, name in enumerate(names):
        if name == ".text" or (name.startswith(".rodata") and sh[i][5]):
            align = max(4, sh[i][8])
            pos = (pos + align - 1) & -align
            bases[i] = pos
            maps[pos] = text if i == text_idx else raw(i)
            sizes[name] = sh[i][5]
            pos += sh[i][5]
    for name, value, _, _, _, sec in syms:
        if cz(strings, name) == entry_symbol:
            start = bases[sec] + (value & ~int(machine == 40))
    assert start is not None

    def rd(off):
        return struct.unpack_from("<I", text, off)[0]

    def wr(off, value):
        struct.pack_into("<I", text, off, value & MASK)

    relcounts = {}
    for i, h in enumerate(sh):
        if h[1] not in (4, 9) or h[7] != text_idx:
            continue
        assert h[6] == symidx
        for off, info, *add in struct.iter_unpack("<IIi" if h[1] == 4 else "<II", raw(i)):
            reloc = info & 255
            relcounts[reloc] = relcounts.get(reloc, 0) + 1
            if machine == 243 and reloc == 51:
                continue  # R_RISCV_RELAX, deliberately do not relax
            _, value, _, _, _, sec = syms[info >> 8]
            s = bases[sec] + value + (add[0] if add else 0)
            p = bases[text_idx] + off
            ins = rd(off)
            if machine == 243 and reloc == 26:   # R_RISCV_HI20
                wr(off, (ins & 0xfff) | ((s + 0x800) & ~0xfff))
            elif machine == 243 and reloc == 27:  # R_RISCV_LO12_I
                wr(off, (ins & 0xfffff) | ((s & 0xfff) << 20))
            elif machine == 243 and reloc == 16:  # R_RISCV_BRANCH
                d = s - p
                assert -4096 <= d < 4096 and not d & 1
                wr(off, (ins & 0x01fff07f) | ((d & 0x1000) << 19) |
                   ((d & 0x7e0) << 20) | ((d & 0x1e) << 7) | ((d & 0x800) >> 4))
            elif machine == 243 and reloc == 17:  # R_RISCV_JAL
                d = s - p
                assert -(1 << 20) <= d < (1 << 20) and not d & 1
                wr(off, (ins & 0xfff) | ((d & 0x100000) << 11) |
                   ((d & 0x7fe) << 20) | ((d & 0x800) << 9) | (d & 0xff000))
            elif machine == 40 and reloc == 2:  # R_ARM_ABS32 literal pool
                wr(off, s + ins)
            else:
                raise ValueError((machine, reloc, hex(off)))
    return start, maps, sizes, relcounts


class Memory:
    def __init__(self, maps):
        self.maps = maps
        self.stack = {}

    def read(self, addr, size):
        for base, block in self.maps.items():
            off = addr - base
            if 0 <= off <= len(block) - size:
                return int.from_bytes(block[off:off+size], "little")
        return sum(self.stack[addr+b] << (8*b) for b in range(size))

    def write(self, addr, size, n):
        assert STACK - 8192 <= addr < STACK and addr + size <= STACK
        for b in range(size):
            self.stack[addr + b] = n >> (8*b) & 255


def rv32(start, maps, word):
    mem = Memory(maps)
    r = [0] * 32
    r[1], r[2], r[10] = STOP, STACK, word
    pc = start
    for count in range(1, 2001):
        i = mem.read(pc, 4)
        op, rd, f, s1, s2 = i & 127, i >> 7 & 31, i >> 12 & 7, i >> 15 & 31, i >> 20 & 31
        u, v, imm = r[s1], r[s2], signed(i >> 20, 12)
        nxt, w = pc + 4, None
        if op == 0x37:
            w = i & 0xfffff000
        elif op == 0x17:
            w = pc + (i & 0xfffff000)
        elif op == 0x13:
            if f == 0: w = u + imm
            elif f == 1: w = u << s2
            elif f == 2: w = int(signed(u) < imm)
            elif f == 3: w = int(u < (imm & MASK))
            elif f == 4: w = u ^ imm
            elif f == 5: w = (signed(u) if i & 0x40000000 else u) >> s2
            elif f == 6: w = u | imm
            elif f == 7: w = u & imm
        elif op == 0x33:
            code = i >> 25
            if code == 1:
                assert f == 0
                w = u * v
            else:
                assert code in (0, 32)
                if f == 0: w = u - v if code else u + v
                elif f == 1: w = u << (v & 31)
                elif f == 2: w = int(signed(u) < signed(v))
                elif f == 3: w = int(u < v)
                elif f == 4: w = u ^ v
                elif f == 5: w = (signed(u) if code else u) >> (v & 31)
                elif f == 6: w = u | v
                elif f == 7: w = u & v
        elif op == 0x03:
            assert f in (0, 1, 2, 4, 5)
            size = 1 << (f & 3)
            w = mem.read((u + imm) & MASK, size)
            if f <= 2:
                w = signed(w, 8 * size)
        elif op == 0x23:
            off = signed(((i >> 25) << 5) | rd, 12)
            mem.write((u + off) & MASK, 1 << f, v)
        elif op == 0x63:
            take = {0: u == v, 1: u != v, 4: signed(u) < signed(v),
                    5: signed(u) >= signed(v), 6: u < v, 7: u >= v}[f]
            if take:
                off = ((i >> 31) << 12) | ((i >> 7 & 1) << 11) | ((i >> 25 & 63) << 5) | (i >> 7 & 30)
                nxt = pc + signed(off, 13)
        elif op == 0x6f:
            off = ((i >> 31) << 20) | (i & 0xff000) | ((i >> 20 & 1) << 11) | (i >> 20 & 0x7fe)
            nxt, w = pc + signed(off, 21), pc + 4
        elif op == 0x67 and f == 0:
            nxt, w = (u + imm) & ~1, pc + 4
        else:
            raise ValueError(f"RV32 insn {i:08x} at {pc:08x}")
        if w is not None and rd:
            r[rd] = w & MASK
        if nxt == STOP:
            assert r[2] == STACK
            return r[10], count
        assert nxt & 3 == 0
        pc = nxt
    raise ValueError(f"RV32 loop cap for {word:08x}")


def thumb(start, maps, word):
    mem = Memory(maps)
    r = [0] * 16
    r[0], r[13], r[14] = word, STACK, STOP | 1
    pc = start
    n = z = c = v = False

    def nz(t):
        nonlocal n, z
        t &= MASK
        n, z = bool(t >> 31), t == 0
        return t

    def add(a, b, carry=0):
        nonlocal c, v
        t = a + b + carry
        c = t > MASK
        v = not -(1 << 31) <= signed(a) + signed(b) + carry < (1 << 31)
        return nz(t)

    def sub(a, b):
        return add(a, MASK ^ b, 1)

    def shift(kind, a, s):
        nonlocal c
        if s == 0:
            return nz(a)
        if kind == 0:  # LSL
            c = s <= 32 and bool((a >> (32 - s)) & 1)
            return nz(a << s if s < 32 else 0)
        if kind == 1:  # LSR
            c = s <= 32 and bool((a >> (s - 1)) & 1)
            return nz(a >> s)
        if kind == 2:  # ASR
            c = bool((a >> min(s - 1, 31)) & 1)
            return nz(signed(a) >> s)
        raise ValueError(kind)

    for count in range(1, 2001):
        h = mem.read(pc, 2)
        nxt = pc + 2
        rd, rs, t = h & 7, h >> 3 & 7, h >> 6 & 7
        if h & 0xf800 == 0x1800:
            b = t if h & 0x0400 else r[t]
            r[rd] = sub(r[rs], b) if h & 0x0200 else add(r[rs], b)
        elif h & 0xe000 == 0:
            k, s = h >> 11 & 3, h >> 6 & 31
            r[rd] = shift(k, r[rs], s or (32 if k else 0))
        elif h & 0xe000 == 0x2000:
            k, i, dst = h >> 11 & 3, h & 255, h >> 8 & 7
            if k == 0: r[dst] = nz(i)
            elif k == 1: sub(r[dst], i)
            elif k == 2: r[dst] = add(r[dst], i)
            else: r[dst] = sub(r[dst], i)
        elif h & 0xfc00 == 0x4000:
            k, a, b = h >> 6 & 15, r[rd], r[rs]
            if k == 0: r[rd] = nz(a & b)
            elif k == 1: r[rd] = nz(a ^ b)
            elif 2 <= k <= 4: r[rd] = shift(k - 2, a, b & 255)
            elif k == 5: r[rd] = add(a, b, c)
            elif k == 6: r[rd] = add(a, MASK ^ b, c)
            elif k == 8: nz(a & b)
            elif k == 9: r[rd] = sub(0, b)
            elif k == 10: sub(a, b)
            elif k == 11: add(a, b)
            elif k == 12: r[rd] = nz(a | b)
            elif k == 13: r[rd] = nz(a * b)
            elif k == 14: r[rd] = nz(a & ~b)
            elif k == 15: r[rd] = nz(~b)
            else: raise ValueError((hex(h), hex(pc)))
        elif h & 0xfc00 == 0x4400:
            k = h >> 8 & 3
            dst, src = rd | (h >> 4 & 8), h >> 3 & 15
            if k == 0:
                assert dst != 15 and src != 15
                r[dst] = (r[dst] + r[src]) & MASK
            elif k == 1:
                assert dst != 15 and src != 15
                sub(r[dst], r[src])
            elif k == 2:
                assert dst != 15 and src != 15
                r[dst] = r[src]
            else:
                assert r[src] & 1  # BX must remain in Thumb mode
                nxt = r[src] & ~1
        elif h & 0xf800 == 0x4800:
            r[h >> 8 & 7] = mem.read(((pc + 4) & ~3) + 4 * (h & 255), 4)
        elif h & 0xf000 == 0x5000:
            k, addr = h >> 9 & 7, (r[rs] + r[t]) & MASK
            if k <= 2:
                mem.write(addr, (4, 2, 1)[k], r[rd])
            else:
                size = (1, 4, 2, 1, 2)[k-3]
                x = mem.read(addr, size)
                r[rd] = (signed(x, size * 8) & MASK) if k in (3, 7) else x
        elif h & 0xe000 == 0x6000 or h & 0xf000 == 0x8000:
            size = 2 if h & 0x8000 else (1 if h & 0x1000 else 4)
            addr = (r[rs] + (h >> 6 & 31) * size) & MASK
            if h & 0x0800: r[rd] = mem.read(addr, size)
            else: mem.write(addr, size, r[rd])
        elif h & 0xf000 == 0x9000:
            dst, addr = h >> 8 & 7, r[13] + 4 * (h & 255)
            if h & 0x0800: r[dst] = mem.read(addr, 4)
            else: mem.write(addr, 4, r[dst])
        elif h & 0xff00 == 0xb000:
            r[13] += (-1 if h & 128 else 1) * (h & 127) * 4
        elif h & 0xf600 == 0xb400:
            pop = bool(h & 0x0800)
            inds = [i for i in range(8) if h >> i & 1]
            if h & 0x100: inds.append(15 if pop else 14)
            if not pop: r[13] -= 4 * len(inds)
            for j, dst in enumerate(inds):
                addr = r[13] + 4*j
                if pop:
                    val = mem.read(addr, 4)
                    if dst == 15:
                        assert val & 1
                        nxt = val & ~1
                    else:
                        r[dst] = val
                else:
                    mem.write(addr, 4, r[dst])
            if pop: r[13] += 4 * len(inds)
        elif h & 0xf000 == 0xd000:
            cond = h >> 8 & 15
            take = (z, not z, c, not c, n, not n, v, not v, c and not z, not c or z,
                    n == v, n != v, not z and n == v, z or n != v)[cond]
            if take: nxt = pc + 4 + (signed(h & 255, 8) << 1)
        elif h & 0xf800 == 0xe000:
            nxt = pc + 4 + (signed(h & 2047, 11) << 1)
        elif h == 0xbf00:
            pass
        else:
            raise ValueError(f"Thumb insn {h:04x} at {pc:08x}")
        if nxt == STOP:
            assert r[13] == STACK
            return r[0], count
        pc = nxt
    raise ValueError(f"Thumb loop cap for {word:08x}")


def aggregate(calls):
    s = sorted(c[2] for c in calls)
    return {"n": len(s), "min": s[0], "mean": sum(s) / len(s), "p50": s[(len(s)-1)//2],
            "p99": s[math.ceil(.99*len(s))-1], "max": s[-1],
            "instructions_for_max_first_word": next(f"0x{x:08x}" for x, _, n in calls if n == s[-1])}


def run_targets(build: Path, report, rows, y):
    llvm.initialize_all_targets()
    llvm.initialize_all_asmprinters()
    ir = companion(report, rows)
    (build / "kernel.ll").write_text(ir, encoding="ascii")
    grid = [w+j for w in range(START, END, 2048) for j in (0, 1024, 2047)]
    misses = [0, 0x80000000, START-1, END, START | 0x80000000, 0x7f800001, 0xffffffff]
    result = {"llvm": llvm.llvm_version_info, "opt": "LLVM default O2 module + target pipeline",
              "source": "LLVM IR transcription of generated C; actual ELF instruction model, not pinned clang/QEMU",
              "development_grid": "every 2048-word stratum at offsets 0, 1024 and 2047 plus 7 known misses",
              "grid_sha256": hashlib.sha256(struct.pack(f"<{len(grid)+len(misses)}I", *grid, *misses)).hexdigest(),
              "dispatch_costs_include_return": True, "targets": {}}
    for name, triple, cpu, fs, run in (
        ("rv32im", "riscv32-unknown-elf", "generic-rv32", "+m,-c", rv32),
        ("thumbv6m", "thumbv6m-none-eabi", "cortex-m0plus", "", thumb),
    ):
        mod = llvm.parse_assembly(ir)
        tm = llvm.Target.from_triple(triple).create_target_machine(
            cpu=cpu, features=fs, opt=2, reloc="static", codemodel="small")
        mod.triple = triple
        mod.data_layout = str(tm.target_data)
        mod.verify()
        pto = llvm.create_pipeline_tuning_options(speed_level=2)
        pb = llvm.create_pass_builder(tm, pto)
        pb.getModulePassManager().run(mod, pb)
        asm = tm.emit_assembly(mod)
        obj = tm.emit_object(mod)
        (build / f"{name}.s").write_text(asm, encoding="ascii")
        (build / f"{name}.o").write_bytes(obj)
        start, maps, sizes, relocs = image(obj)
        hits, fails = [], []
        for x in grid + misses:
            actual, count = run(start, maps, x)
            inside = START <= x < END
            expect = int(y[x - START]) if inside else MASK
            assert actual == expect, f"{name} {x:08x}: {actual:08x} != {expect:08x}"
            (hits if inside else fails).append((x, actual, count))
        raw = b"".join(struct.pack("<III", *r) for r in hits + fails)
        (build / f"{name}-trace.bin").write_bytes(raw)
        result["targets"][name] = {
            "triple": triple, "cpu": cpu, "feature_string": fs, "mismatch": 0,
            "elf_sha256": hashlib.sha256(obj).hexdigest(), "trace_sha256": hashlib.sha256(raw).hexdigest(),
            "size_by_section": sizes, "code_and_table_bytes": sum(sizes.values()), "text_relocs": relocs,
            "in_range": aggregate(hits), "miss": aggregate(fails),
        }
    return result
