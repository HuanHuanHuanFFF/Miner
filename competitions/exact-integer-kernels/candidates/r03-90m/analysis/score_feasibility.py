"""Compute optimistic score bounds within explicit replacement assumptions."""

import json
import math
from pathlib import Path


ARCHITECTURES = ('rv32im', 'thumbv6m')
FUNCTIONS = ('exp', 'tanh', 'sigmoid')


def minimum_if_only_one_function_replaced(record, replacement, floor):
    lane_geomeans = [
        floor if function == replacement else record[target][function]
        for target in ARCHITECTURES for function in FUNCTIONS
    ]
    return math.prod(lane_geomeans) ** (1 / len(lane_geomeans))


def ideal_typical_budget(target, table_bytes, outside_typical_floor):
    size_cost = math.sqrt(1 + table_bytes / 65536)
    return (target / (size_cost * outside_typical_floor ** .45)) ** (1 / .55)


def main():
    data = json.loads(Path(__file__).with_name('score-reference.json').read_text(encoding='utf-8'))
    champion, parent = data['current'], data['parent']
    target = champion['overall'] / 5
    floor = 2
    if any(data['current'][a]['S'] <= 0 for a in ARCHITECTURES):
        raise ValueError('positive platform scores required')
    one_platform = {a: math.sqrt(champion[a]['S'] * floor) for a in ARCHITECTURES}
    # A deliberately looser bound grants a one-instruction return for every input.
    one_function = {f: minimum_if_only_one_function_replaced(parent, f, 1) for f in FUNCTIONS}
    budget = {b: {f: ideal_typical_budget(target, b, f) for f in (2, 5, 8)}
              for b in (0, 8192, 16384, 32768, 65536)}
    print(json.dumps({
        'target_s_strictly_below': target,
        'ideal_floor_on_computing_then_returning': floor,
        'unmodified_platform_minimum_s_with_two_instruction_assumption': one_platform,
        'one_replaced_function_minimum_s_granting_one_instruction_and_zero_size': one_function,
        'typical_geomean_budget_by_size_and_other_group_floor': budget,
    }, indent=2))


if __name__ == '__main__':
    main()
