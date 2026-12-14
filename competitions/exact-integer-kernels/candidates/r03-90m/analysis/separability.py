"""Calculate sharing lower bounds from binary32 output witnesses."""

from collections import defaultdict
import csv
import json
from pathlib import Path
import sys


def minimum_templates(values, tolerance):
    """Cover integer witnesses with the fewest intervals of fixed width."""
    limit = float('-inf')
    templates = 0
    for value in sorted(values):
        if value > limit:
            templates += 1
            limit = value + tolerance
    return templates


def main(path):
    groups = defaultdict(lambda: [[], []])
    with path.open(newline='', encoding='utf-8-sig') as source:
        for row in csv.DictReader(source):
            key = row['function'], int(row['bits'])
            groups[key][0].append(int(row['slope']))
            groups[key][1].append(int(row['curvature']))
    results = []
    for (function, bits), (slopes, curvatures) in sorted(groups.items()):
        additive = minimum_templates(slopes, 2)
        after_affine = minimum_templates(curvatures, 4)
        results.append({
            'function': function, 'residual_bits': bits, 'witness_cells': len(slopes),
            'additive_templates_at_least': additive,
            'affine_plus_residual_templates_at_least': after_affine,
            'affine_plus_dense_1bit_residual_bytes_at_least': after_affine * (1 << bits) // 8,
        })
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
