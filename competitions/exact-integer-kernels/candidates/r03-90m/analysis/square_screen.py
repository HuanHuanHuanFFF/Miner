"""Screen exact one-product quadratics with dyadic factors and no intermediate truncation."""

from bisect import bisect_left
from collections import defaultdict
import csv
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import sys


def curvature_grid(bits, ones):
    half = (1 << (bits - 1)) - 1
    numerators = [n for n in range(1, 256, 2) if n.bit_count() <= ones]
    # Curvatures below 2 and far above the maximum observed mantissa word are
    # immaterial to a rejection, but this range is wider than either boundary.
    return sorted({
        2 * half * half * n * (Fraction(2) ** exponent)
        for n, exponent in product(numerators, range(-70, 40))
    })


def matches(curvature, grid):
    value = abs(curvature)
    if value <= 2:
        return True
    first = bisect_left(grid, value - 2)
    return first != len(grid) and grid[first] <= value + 2


def main(path):
    groups = defaultdict(list)
    with path.open(newline='', encoding='utf-8-sig') as source:
        for row in csv.DictReader(source):
            groups[row['function'], int(row['bits'])].append(int(row['curvature']))
    grids = {(bits, ones): curvature_grid(bits, ones)
             for bits in {bits for _, bits in groups} for ones in (1, 2, 3)}
    results = []
    for (function, bits), curvatures in sorted(groups.items()):
        exact_counts = {ones: sum(not matches(value, grids[bits, ones])
                                 for value in set(curvatures)) for ones in (1, 2, 3)}
        counts = {ones: sum(not matches(value, grids[bits, ones]) for value in curvatures)
                  for ones in (1, 2, 3)}
        results.append({
            'function': function, 'residual_bits': bits, 'witness_cells': len(curvatures),
            'excluded_cells': counts, 'distinct_excluding_witnesses': exact_counts,
        })
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
