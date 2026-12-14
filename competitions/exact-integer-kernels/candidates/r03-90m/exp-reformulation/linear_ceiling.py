"""Necessary table size for a single affine-correction exp architecture.

This is a restricted-class lower bound, not a universal algorithm lower bound.
Any affine approximation on a cell inside a binary32 output binade has
worst-case error at least 2^23*h^2/16 ulp for natural-x cell width h.
It follows from the midpoint second difference and exp'' >= 2^23 in
output-ulp units. Output-binade splits can remove at most B cells from the
global count bound; B is explicitly subtracted below.
"""
import json
import math
from pathlib import Path

def main():
    out = {'scope':'one affine arithmetic correction per table cell; arbitrary nonuniform cells',
           'not_a_bound_on':['quadratic/cubic kernels','factorizations','multi-level tables','arbitrary integer circuits'],
           'assumptions':['cell uses an affine real expression before rounding',
                          'uniform per-cell absolute error bound in output ulps',
                          'input interval is contiguous in real x',
                          'data bytes per cell are an optimistic model, not a mandatory layout'],
           'formula':'rows >= ceil(length/sqrt(16*epsilon/2^23)) - output_binade_boundaries',
           'cases':[]}
    for a,b in [(-8.,8.),(-4.,4.),(-4.,0.),(-4.,-1.)]:
        boundaries = math.floor(b/math.log(2))-math.ceil(a/math.log(2))+1
        # Partition additionally at input binades. Inside each piece the float
        # grid is uniform, so three symmetric grid points span all but fewer
        # than four spacings of the cell. Subnormal powers below -126 are harmless
        # extra cuts, retained to make this count deliberately conservative.
        input_cuts = sum(a < sn*math.ldexp(1., e) < b
                         for sn in (-1,1) for e in range(-149,128)) + (a < 0 < b)
        spacing = math.ldexp(1.,math.floor(math.log2(max(abs(a),abs(b))))-23)
        for epsilon in [1/32,1/16,1/8,1/4]:
            h = math.sqrt(16*epsilon/(1 << 23))
            rows = max(0, math.ceil((b-a)/h)-boundaries)
            discrete_rows=max(0,math.ceil((b-a)/(h+4*spacing))-boundaries-input_cuts)
            out['cases'].append({'interval':[a,b],'max_error_ulp':epsilon,
                'max_cell_width':h,'output_binade_boundaries':boundaries,
                'minimum_rows':rows,'optimistic_bytes_at_4_per_row':4*rows,
                'binary32_conservative_minimum_rows':discrete_rows,
                'binary32_optimistic_bytes_at_4_per_row':4*discrete_rows,
                'input_binade_cuts':input_cuts,'conservative_max_input_spacing':spacing,
                'bytes_at_5_per_row':5*rows,'bytes_at_8_per_row':8*rows,
                'fraction_of_64k_at_4_per_row':4*rows/65536})
    path=Path(__file__).with_name('linear-ceiling.json')
    path.write_text(json.dumps(out,indent=2))
    print(json.dumps(out,indent=2))

if __name__ == '__main__': main()
