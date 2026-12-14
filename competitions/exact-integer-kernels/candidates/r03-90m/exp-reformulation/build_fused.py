"""Generate the direct-bit-domain fused quadratic, recording per-row bounds."""
from decimal import Decimal, ROUND_FLOOR, ROUND_HALF_EVEN, ROUND_CEILING, localcontext
from pathlib import Path
import argparse, hashlib, json
from build import array

def coefficients(precision):
    a, meta, records = [], [], []
    with localcontext() as ctx:
        ctx.prec = precision
        two=Decimal(2); ln2=two.ln()
        T=Decimal(2048)
        for e in (0,1):
            dx=two**(e-23)
            for j in range(2048):
                center=-(two**e + (Decimal(j)*4096+2048)*dx)
                exponent=int((center/ln2).to_integral_value(rounding=ROUND_FLOOR))
                A=center.exp()*two**(31-exponent)
                high=int(A>=3*two**30)
                s=16-2*e-high
                Q=two**(-s)
                Qtrue=A*dx*dx/2
                # Recenter the curvature mismatch at its minimax constant.
                A0=A+(Qtrue-Q)*T*T/2
                v=int(A0.to_integral_value(rounding=ROUND_HALF_EVEN))
                actual_high=int(v>=0xc0000000)
                k=(v >> 29)+((v & 0x1fffffff)>=0x10000000)
                delta=(v>>(7+e+actual_high))-(k<<(22-e-actual_high))
                product_bound=max(abs(t*(t-delta)) for t in (-2048,2047))
                actual_s=16-2*e-actual_high
                actual_Q=two**(-actual_s)
                actual_L=(Decimal(k)*two**(6+e)+Decimal(delta)*actual_Q)
                # Complete real-arithmetic error + final product floor.
                constant_error=abs(Decimal(v)-A-(Qtrue-actual_Q)*T*T/2)
                quadratic_error=abs(Qtrue-actual_Q)*T*T/2
                slope_error=abs(actual_L-A*dx)*T
                tail=A*(T*dx).exp()*(T*dx)**3/6
                radius=int((constant_error+quadratic_error+slope_error+tail+1).to_integral_value(rounding=ROUND_CEILING))
                lo=(center-T*dx).exp()*two**(31-exponent)
                hi=(center+T*dx).exp()*two**(31-exponent)
                invalid=(product_bound >= 2**32 or lo < 2**31+radius or hi > 2**32-radius
                         or not 1 <= radius < 128 or not 0 < v < 2**32)
                a.append(0 if invalid else v)
                meta.append(0 if invalid else exponent+127+(radius<<8))
                records.append({'e':e,'cell':j,'radius':radius,'product_abs_bound':product_bound,'disabled':bool(invalid)})
    return a,meta,records

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--single-multiply',action='store_true')
    args=p.parse_args()
    a,m,records=coefficients(80)
    assert (a,m,records)==coefficients(140)
    source=(array('uint32_t','eik_r03_fused_a',a)+array('uint16_t','eik_r03_fused_meta',m)).encode()
    source+=Path(__file__).with_name('fused_exp.c').read_bytes()
    if args.single_multiply:
        source=source.replace(b'    uint32_t linear = ((uint32_t)t * k) << (6u+e);',b'''    uint32_t linear;
    if (k <= 6u) {
        linear = (uint32_t)t << (8u+e);
        if (k != 4u) linear += (uint32_t)t << (6u+e+(k==6u));
    } else {
        linear = (uint32_t)t << (9u+e);
        if (k == 7u) linear -= (uint32_t)t << (6u+e);
    }''')
    source+=b'\nuint32_t probe_exp(uint32_t w) { return eik_r03_fused_exp(w); }\n'
    args.output.write_bytes(source)
    Path(__file__).with_name('fused-row-bounds.json').write_text(json.dumps(records,separators=(',',':')))
    print(json.dumps({'source_sha256':hashlib.sha256(source).hexdigest(),'source_bytes':len(source),
        'table_bytes':len(a)*6,'rows':len(a),'disabled_rows':sum(r['disabled'] for r in records),
        'maximum_radius':max(r['radius'] for r in records),'single_multiply':args.single_multiply},indent=2))

if __name__=='__main__':main()
