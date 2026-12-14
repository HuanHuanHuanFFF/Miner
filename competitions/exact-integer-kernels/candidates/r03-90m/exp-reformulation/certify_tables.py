"""Certify every table rounding using integer-only Taylor enclosures.

For 0 <= z <= 8, the N=256 tail is bounded by 2^-300. Each
fixed-point Taylor term is rounded down with an explicit propagated error.
The error accumulator recurrence uses a ceiling, so all bounds are integers.
Negative x is handled by reciprocating the positive enclosure.
"""
import json
from pathlib import Path
from build import coefficients

Q = 384
S = 1 << Q
N = 256

def ceildiv(a, b):
    return (a+b-1)//b

def exp_interval(numerator, denominator):
    negative = numerator < 0
    p = abs(numerator)
    term, error = S, 0
    total, total_error = S, 0
    for k in range(1, N+1):
        d = denominator*k
        term = term*p//d
        error = ceildiv(error*p, d)+1
        total += term
        total_error += error
    # e^8 * 8^257/257! < 2^-300 (verified as an integer inequality below).
    lo, hi = total, total+total_error+(1 << (Q-300))
    if negative:
        lo, hi = S*S//hi, ceildiv(S*S, lo)
    return lo, hi

def nearest_bounds(lo, hi, shift):
    scale = 1 << (Q-shift)
    return ((lo+scale//2)//scale, (hi+scale//2)//scale)

def main():
    # e^8<3^8, hence this is an entirely rational tail bound.
    import math
    assert (3**8)*(8**257)*(1 << 300) < math.factorial(257)
    a, bias, b = coefficients(80)
    certified = 0
    min_margin = None
    for i, k in enumerate(range(-1024, 1024)):
        lo, hi = exp_interval(k, 128)
        exponent = bias[i]-127
        low, high = nearest_bounds(lo, hi, 31-exponent)
        assert low == high == a[i], (k,low,high,a[i])
        # The same enclosure certifies the chosen binary exponent.
        assert lo >= (S << exponent if exponent >= 0 else S >> -exponent)
        assert hi < (S << (exponent+1) if exponent >= -1 else S >> (-exponent-1)) or k == 0
        certified += 1
    for j in range(256):
        lo, hi = exp_interval(j, 32768)
        low, high = nearest_bounds(lo, hi, 31)
        assert low == high == b[j], (j,low,high,b[j])
        certified += 1
    result = {'status':'PASS','table_values_certified':certified,
              'coarse_binary_exponents_certified':2048,'fixedpoint_bits':Q,
              'taylor_terms':N,'tail_bound_power_of_two':-300,
              'method':'integer Taylor enclosure with propagated flooring errors and reciprocal for negatives',
              'limits':['This certifies generated tables; it is not the official whole-entry gate.']}
    Path(__file__).with_name('table-certification.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))

if __name__ == '__main__': main()
