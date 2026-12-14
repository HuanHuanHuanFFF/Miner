"""Trace the acyclic RV32IM subset used by the saved exp probes."""

import operator
from pathlib import Path
import re
import struct


MASK = (1 << 32) - 1
FORMATS = {1: '<B', 2: '<H', 4: '<I'}


def signed(word):
    return (word ^ 0x80000000) - 0x80000000


R_OPS = {
    'add': operator.add, 'sub': operator.sub, 'mul': operator.mul,
    'mulhu': lambda a, b: (a * b) >> 32, 'and': operator.and_, 'or': operator.or_,
    'xor': operator.xor, 'sltu': operator.lt,
    'sll': lambda a, b: a << (b & 31), 'srl': lambda a, b: a >> (b & 31),
    'sra': lambda a, b: signed(a) >> (b & 31),
}
I_OPS = {
    'addi': 'add', 'andi': 'and', 'ori': 'or', 'xori': 'xor',
    'sltiu': 'sltu', 'slli': 'sll', 'srli': 'srl', 'srai': 'sra',
}
U_OPS = {'mv': int, 'not': operator.invert, 'neg': operator.neg,
         'zext.b': lambda a: a & 255, 'snez': bool}
R_BRANCHES = {
    'beq': operator.eq, 'bne': operator.ne, 'bltu': operator.lt, 'bgeu': operator.ge,
    'blt': lambda a, b: signed(a) < signed(b), 'bge': lambda a, b: signed(a) >= signed(b),
}
Z_BRANCHES = {'beqz': lambda a: a == 0, 'bnez': bool,
              'bgez': lambda a: signed(a) >= 0, 'bltz': lambda a: signed(a) < 0}
LOAD_WIDTH = {'lw': 4, 'lhu': 2, 'lbu': 1}


def parse_assembly(filename, symbol):
    lines = filename.read_text(encoding='utf-8-sig').splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip() == symbol + ':')
    instructions, labels = [], {}
    for line in lines[start + 1:]:
        line = line.split('#', 1)[0].strip()
        if not line:
            continue
        if line.endswith(':'):
            if not line.startswith('.L'):
                break
            labels[line[:-1]] = len(instructions)
        elif not line.startswith('.'):
            opcode, *rest = line.split(None, 1)
            operands = tuple(arg.strip() for arg in rest[0].split(',')) if rest else ()
            instructions.append((opcode, operands))
    return instructions, labels


class Tables:
    def __init__(self, generated, specifications):
        self.symbols = {}
        self.regions = []
        address = 0x10000
        source = generated.read_text(encoding='utf-8')
        for symbol, name, width, count in specifications:
            pattern = r'\b' + re.escape(name) + r'\s*\[\d+\]\s*=\s*\{(.*?)\};'
            initializer = re.search(pattern, source, re.S)
            if initializer is None:
                raise ValueError(f'missing initializer for {name} in {generated}')
            numbers = re.findall(r'(?<!\w)(?:0x[0-9a-fA-F]+|[0-9]+)(?:u|U)?', initializer[1])
            values = [int(value.rstrip('uU'), 0) for value in numbers]
            if len(values) != count:
                raise ValueError(f'{name}: expected {count} entries, got {len(values)}')
            data = b''.join(struct.pack(FORMATS[width], value) for value in values)
            self.symbols[symbol] = address
            self.regions.append((address, data))
            address += (len(data) + 4095) & -4096

    def immediate(self, value):
        relocated = re.fullmatch(r'%(hi|lo)\((\w+)\)', value)
        if relocated is None:
            return int(value, 0)
        kind, symbol = relocated.groups()
        return self.symbols[symbol] >> 12 if kind == 'hi' else 0

    def read(self, address, width):
        for start, data in self.regions:
            offset = address - start
            if 0 <= offset <= len(data) - width:
                return struct.unpack_from(FORMATS[width], data, offset)[0]
        raise ValueError(f'out-of-range {width}-byte read at {address:#x}')


class Trace:
    def __init__(self, assembly, symbol, tables):
        self.instructions, self.labels = parse_assembly(Path(assembly), symbol)
        self.tables = tables

    def execute(self, word):
        reg = {'a0': word, 'zero': 0, 'x0': 0}
        count = pc = 0
        while count < len(self.instructions) and pc < len(self.instructions):
            op, args = self.instructions[pc]
            count += 1
            pc += 1
            if op == 'ret':
                return reg['a0'], count
            if op == 'j':
                pc = self.labels[args[0]]
                continue
            if op in R_BRANCHES:
                a, b, destination = args
                if R_BRANCHES[op](reg[a], reg[b]):
                    pc = self.labels[destination]
                continue
            if op in Z_BRANCHES:
                a, destination = args
                if Z_BRANCHES[op](reg[a]):
                    pc = self.labels[destination]
                continue

            destination, *operands = args
            result = self.calculate(op, operands, reg)
            if destination not in ('zero', 'x0'):
                reg[destination] = result & MASK
        raise ValueError(f'exp probe did not return for {word:#010x}')

    def calculate(self, op, operands, reg):
        if op in R_OPS:
            a, b = operands
            return R_OPS[op](reg[a], reg[b])
        if op in I_OPS:
            a, b = operands
            return R_OPS[I_OPS[op]](reg[a], self.tables.immediate(b) & MASK)
        if op in U_OPS:
            return U_OPS[op](reg[operands[0]])
        if op == 'li':
            result = self.tables.immediate(operands[0])
            if not -2048 <= result <= 2047:
                raise ValueError('unexpanded multi-instruction li')
            return result
        if op == 'lui':
            return self.tables.immediate(operands[0]) << 12
        if op in LOAD_WIDTH:
            address = re.fullmatch(r'(-?\d+)\((\w+)\)', operands[0])
            offset, base = address.groups()
            return self.tables.read(reg[base] + int(offset), LOAD_WIDTH[op])
        raise ValueError(f'unsupported opcode {op}')
