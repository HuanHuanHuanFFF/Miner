"""Generate cells using a ceiling-coded slope and unsigned fused product."""
from decimal import Decimal, ROUND_FLOOR, ROUND_HALF_EVEN, ROUND_CEILING, localcontext
from pathlib import Path
import argparse, hashlib, json
from build import array

def coefficients(precision):
    a,packed,records=[],[],[]
    with localcontext() as ctx:
        ctx.prec=precision
        two=Decimal(2); ln2=two.ln(); T=Decimal(4096)
        for e in (0,1):
            dx=two**(e-23)
            for j in range(2048):
                start=-(two**e+Decimal(j)*T*dx)
                exponent=int((start/ln2).to_integral_value(rounding=ROUND_FLOOR))
                A=start.exp()*two**(31-exponent)
                high=int(A>=3*two**30)
                s=16-2*e-high; Q=two**(-s)
                Qtrue=A*dx*dx/2; D=Qtrue-Q
                C0=A-D*T*T/8
                L=A*dx-D*T
                c0=int(C0.to_integral_value(rounding=ROUND_HALF_EVEN))
                H=int((L*two**s).to_integral_value(rounding=ROUND_HALF_EVEN))
                unit=1 << (20-e-high)
                k=(H+unit-1)//unit
                d=k*unit-H
                actual_L=Decimal(H)*Q
                radius_real=(abs(Decimal(c0)-C0)+abs(actual_L-L)*T
                    +abs(D)*T*T/8+A*(T*dx).exp()*(T*dx)**3/6+1)
                required=int(radius_real.to_integral_value(rounding=ROUND_CEILING))
                rclass=next((i for i in range(4) if 9*(1<<i)>=required),None)
                radius=9*(1<<rclass) if rclass is not None else 0
                product_bound=4095*(4095+d)
                lo=(start-T*dx).exp()*two**(31-exponent)
                hi=A
                invalid=(rclass is None or product_bound>=2**32 or not 0<=d<2**20
                    or not 16<=k<=47 or lo<2**31+radius or hi>2**32-radius
                    or not 0<c0<2**32)
                p=(d | ((k-16)<<20) | ((s-13)<<25) | ((exponent+6)<<27)
                   | ((rclass or 0)<<30))
                a.append(0 if invalid else c0)
                packed.append(0 if invalid else p)
                records.append({'e':e,'cell':j,'required_radius':required,'radius':radius,
                    'product_abs_bound':product_bound,'k':k,'d':d,'disabled':bool(invalid)})
    return a,packed,records

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path);args=p.parse_args()
    a,m,records=coefficients(80)
    assert (a,m,records)==coefficients(140)
    source=(array('uint32_t','eik_r03_fu_a',a)+array('uint32_t','eik_r03_fu_p',m)).encode()
    source+=Path(__file__).with_name('fused_unsigned.c').read_bytes()
    source+=b'\nuint32_t probe_exp(uint32_t w) { return eik_r03_fused_unsigned(w); }\n'
    args.output.write_bytes(source)
    Path(__file__).with_name('fused-unsigned-row-bounds.json').write_text(json.dumps(records,separators=(',',':')))
    print(json.dumps({'source_sha256':hashlib.sha256(source).hexdigest(),'source_bytes':len(source),
        'table_bytes':len(a)*8,'rows':len(a),'disabled_rows':sum(r['disabled'] for r in records),
        'maximum_required_radius':max(r['required_radius'] for r in records)},indent=2))

if __name__=='__main__':main()
