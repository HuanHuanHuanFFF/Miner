"""Exact rational derivative bound and conservative integer range audit."""
from fractions import Fraction as F
from math import comb
import hashlib,json,pathlib
from build_certified_tail import I,S
R=pathlib.Path(__file__).resolve().parent
# -p^(5)/p=(1-p)(1-30p+150p^2-240p^3+120p^4), p=t/2.
power=[F(1),F(-31,2),F(180,4),F(-390,8),F(360,16),F(-120,32)]
bern=[sum(power[k]*F(comb(i,k),comb(14,k)) for k in range(min(i,5)+1)) for i in range(15)]
assert min(bern)>=-1 and max(bern)<=1
exp=I.rational(1,16).exp_positive()
# 2^24 * exp(2h) * h^5 / 1920 ulps, times 2^16; h=1/32.
interp_hi=F((1<<40)*exp.hi,S*(32**5)*1920)
total=interp_hi+F(5,2)+4
assert total<25
certificate=json.loads((R/'coefficient-certificate.json').read_text())
v_max=[0,0,0];prod_max=0;shift_min=100;dmin=100;dmax=0
for row in certificate['cells']:
    e=row['exponent'];c=row['quantized_coefficients'];d=39-e
    v=abs(c[3])+abs(c[4])+1;v_max[0]=max(v_max[0],v)
    prod_max=max(prod_max,v*32768)
    v=abs(c[2])+v+1;v_max[1]=max(v_max[1],v)
    prod_max=max(prod_max,v*32768)
    v=abs(c[1])+v+1;v_max[2]=max(v_max[2],v)
    prod_max=max(prod_max,v*32768)
    plo,phi=c[0]-v-1,c[0]+v+1
    assert plo>0
    for kind in range(3):
        nlo,nhi=(plo,phi) if kind==0 else ((1<<d)-kind*phi,(1<<d)-kind*plo)
        assert 0<nlo<=nhi<1<<64
        shift_min=min(shift_min,nlo.bit_length()-1-23)
    dmin=min(dmin,d);dmax=max(dmax,d)
assert prod_max<1<<63 and shift_min>=8 and dmin>0 and dmax<64
out={'derivative':'absolute fifth derivative of p is <=p for 0<=p<=1/2',
     'bernstein_degree':14,'bernstein_coefficients':[str(v) for v in bern],
     'bernstein_min':str(min(bern)),'bernstein_max':str(max(bern)),
     'chebyshev_product_bound':'h^5/16','max_halfwidth':'1/32',
     'interpolation_guard_units_upper_rational':str(interp_hi),
     'coefficient_quantization_guard_units':'5/2','integer_horner_guard_units':4,
     'total_guard_units_upper_rational':str(total),'integer_error_radius':25,
     'integer_intermediate_abs_bounds':v_max,'integer_product_abs_bound':prod_max,
     'dyadic_denominator_exponents':[dmin,dmax],'minimum_rounding_shift':shift_min,
     'range_audit':'PASS','coefficient_source_sha256':certificate['source_sha256'],
     'script_sha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()}
(R/'analytic-certificate.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
