"""Replay exact saved RV32IM exp-probe assembly on pinned public score inputs."""

from collections import defaultdict
import argparse
import csv
import ctypes
import hashlib
import json
import math
from pathlib import Path
from statistics import mean

from rv32_trace import Tables, Trace


ROUND_ROOT = Path(__file__).resolve().parent
FACTOR = (('A', 'eik_r03_factor_a', 4, 2048), ('B', 'eik_r03_factor_b', 4, 256),
          ('E', 'eik_r03_factor_bias', 1, 2048))
CASES = {
    'quadratic': ('eik-r02-exp/quadratic.c', 'quadratic', 'exp_cell_quadratic',
                  (('rows', 'eik_r02_exp_rows', 4, 512 * 3),)),
    'wide': ('eik-r03-exp/probe.c', 'factor', 'wide', FACTOR),
    'split32': ('eik-r03-exp/split32.c', 'factor', 'split32', FACTOR),
    'fused': ('eik-r03-exp/fused.c', 'fused', 'fused',
              (('data', 'eik_r03_fused_a', 4, 4096), ('metadata', 'eik_r03_fused_meta', 2, 4096))),
    'unsigned': ('eik-r03-exp/fused-unsigned.c', 'unsigned', 'fusedu',
                 (('A', 'eik_r03_fu_a', 4, 4096), ('P', 'eik_r03_fu_p', 4, 4096))),
}
WEIGHTS = {'typical': .55, 'wide': .30, 'hard': .10, 'uniform': .05}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def binary_oracle(filename, symbol):
    function = getattr(ctypes.CDLL(str(filename.resolve())), symbol)
    function.argtypes = (ctypes.c_uint32,)
    function.restype = ctypes.c_uint32
    return function


def digest_path(file):
    return {'file': file.name, 'sha256': sha256(file)}


def trace_case(case, root, inputs, parent, writer):
    source_ref, asm_ref, symbol, tables = CASES[case]
    source = root / source_ref
    library = root / 'eik-r03' / f'{case}-probe.dll'
    asm = ROUND_ROOT / 'assembly' / f'{asm_ref}-rv32im.s'
    tracer = Trace(asm, symbol, Tables(source, tables))
    native = binary_oracle(library, 'probe_exp')
    samples = defaultdict(list)
    for row in inputs:
        word = int(row['word'], 16)
        output, instructions = tracer.execute(word)
        expected, expected_parent = native(word), parent(word)
        if output != expected:
            raise ValueError(f'{case}:{word:08x}: target-path={output:08x}, host={expected:08x}')
        if output and output != expected_parent:
            raise ValueError(f'{case}:{word:08x}: accepted={output:08x}, parent={expected_parent:08x}')
        group = row['set']
        samples[group].append((instructions, bool(output)))
        writer.writerow((case, group, row['index'], row['word'], f'{output:08x}',
                         f'{expected_parent:08x}', instructions))
    groups = {}
    for name, values in samples.items():
        instructions, coverage = zip(*values)
        groups[name] = {
            'samples': len(values), 'accepted': sum(coverage),
            'mean_standalone_instructions': mean(instructions),
            'mean_standalone_with_ideal_fallback': mean(n + 2 * (not ok) for n, ok in values),
        }
    ideal_geo = math.prod(groups[name]['mean_standalone_with_ideal_fallback'] ** weight
                          for name, weight in WEIGHTS.items())
    return {'case': case, 'source': digest_path(source), 'assembly': digest_path(asm),
            'native_probe': digest_path(library), 'groups': groups,
            'standalone_weighted_geo_with_ideal_fallback': ideal_geo}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('runtime', type=Path)
    parser.add_argument('inputs', type=Path)
    parser.add_argument('raw_results', type=Path)
    args = parser.parse_args()
    with args.inputs.open(encoding='utf-8-sig') as source:
        inputs = [row for line in source if (row := json.loads(line))['function'] == 'exp']
    if not inputs or {row['set'] for row in inputs} != set(WEIGHTS):
        raise ValueError('all four exp input groups are required')
    parent_path = args.runtime / 'eik-r03' / 'parent-0.dll'
    parent = binary_oracle(parent_path, 'baseline_exp')
    with args.raw_results.open('x', newline='', encoding='utf-8') as target:
        writer = csv.writer(target, lineterminator='\n')
        writer.writerow(('case', 'group', 'index', 'word', 'probe', 'parent', 'instructions'))
        results = [trace_case(case, args.runtime, inputs, parent, writer) for case in CASES]
    print(json.dumps({'arch': 'rv32im', 'input_file': digest_path(args.inputs),
                      'raw_results': digest_path(args.raw_results),
                      'parent_library': digest_path(parent_path), 'results': results}, indent=2))


if __name__ == '__main__':
    main()
