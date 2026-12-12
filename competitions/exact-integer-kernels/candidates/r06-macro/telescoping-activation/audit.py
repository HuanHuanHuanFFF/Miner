"""Independent enclosure from the raw table, without importing the synthesizer."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from hashlib import sha256
from math import ceil
from pathlib import Path
import json
import struct

ROOT=Path(__file__).resolve().parent
M,T,Q=1<<23,32768,32768


def tanh_box(x):
    # Direct negative exponential and its adjacent decimal representables.
    with localcontext() as ctx:
        ctx.prec=65
        u=(-2*D(x.numerator)/x.denominator).exp()
        lo,hi=F(u.next_minus()),F(u.next_plus())
    return (1-hi)/(1+hi),(1-lo)/(1+lo)


def check(i,ac,U):
    if not i%128:
        assert ac==U==0
        return None
    H,A=ac//65536,(ac+T)%65536-T
    e=i//128-7
    inc=F(2)**(e-23)
    center=M+(i%128)*2*T
    for t in (-T,T-1):
        u=U+A*t
        assert -(1<<31)<u<1<<31 and abs(u//65536)*T<1<<31
    bound=max(abs(U+A*t) for t in (-T,T-1))
    assert bound+ceil(F(ceil(F(bound,65536))*T,128))<1<<31
    # Bound smooth residual by linear interpolation with per-subinterval curvature.
    previous=None
    worst=F()
    for t in range(-T,T+1,4096):
        y0,y1=tanh_box((center+t)*inc)
        assert F(2)**e<y0<=y1<F(2)**(e+1)
        p=Q*H+U+A*t+F((U+A*t-T)*t,M)-F(33281,2)
        err=max(abs(p-Q*(y/inc-center-t)) for y in (y0,y1))
        if previous is not None:
            low,before=previous
            # Supremum of second derivative of residual. y(1-y^2)
            # increases in this entire domain.
            d2=max(abs(2*Q*inc*y*(1-y*y)+F(2*A,M)) for y in (low,y1))
            worst=max(worst,max(err,before)+d2*4096**2/8)
        previous=y0,err
    total=worst+F(257,2)
    assert total<256,(i,float(total))
    return ceil(total*10**6)


if __name__=="__main__":
    raw=(ROOT/"bank.bin").read_bytes()
    assert len(raw)==4096
    errors=[check(i,*r) for i,r in enumerate(struct.iter_unpack("<ii",raw))]
    out={"script":sha256(Path(__file__).read_bytes()).hexdigest(),"bank":sha256(raw).hexdigest(),
         "max_micro":max(filter(None,errors)),"active":sum(bool(z) for z in errors),"bounds_micro":errors}
    (ROOT/"audit.json").write_bytes((json.dumps(out,indent=2)+"\n").encode())
    print(out["max_micro"],out["active"])
