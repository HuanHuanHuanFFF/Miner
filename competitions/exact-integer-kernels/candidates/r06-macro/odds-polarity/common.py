"""Raw rows, dyadic state, and analytic reference helpers (no target quotient)."""
from decimal import Decimal,localcontext
from fractions import Fraction as F
from functools import lru_cache
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
FWD=HERE.parent/"shared-forward/forward.py"
sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location("odds_frozen_helper",FWD)
t=importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)
SHA=t.sha

LO,HI=0x3d000000,0x41000000
N=1<<17
L=1<<23
SIGN=1<<31
FB=27
ORACLE_BASE=0x40a00000
FNS=("D","S","T")
P2=lambda e:F(2)**e


def hx(w):
    return f"{w:08x}"


def exponent(z):
    e=z.numerator.bit_length()-z.denominator.bit_length()
    return e-(z<P2(e))


def ex(w):
    return (w>>23)-127


def z(w):
    assert LO<=w<=HI
    return ((w&0x7fffff)+L)*P2(ex(w)-23)


def br(w):
    assert 0<=w<0x7f800000
    p=w>>23
    return ((w&0x7fffff)+(L if p else 0))*P2(max(1,p)-150)


def rr(w,f):
    return w-L if f=="T" else w|SIGN if f=="D" else w


@lru_cache(None)
def expbox(x):
    with localcontext(prec=84):
        v=Decimal(x.numerator)/Decimal(x.denominator)
        assert F(v)==x
        q=v.exp()
        return F(q.next_minus()),F(q.next_plus())


def ds(box):
    lo,hi=box
    return 1/(1+hi),1/(1+lo)


def outputs(d,f):
    a,b=d
    if f=="D":
        return a,b
    if f=="S":
        return 1-b,1-a
    assert f=="T"
    return 1-2*b,1-2*a


def odM(M,f):
    return M if f=="D" else 1-M if f=="S" else (1-M)/2


def boxexp(p):
    lo,hi=map(exponent,p)
    assert lo==hi
    return lo


def pair_result(y):
    e=boxexp(y)
    f=P2(23-e)
    c=(126+e)<<23
    lo0,lo1=[(x*f)//1 for x in y]
    q0,q1=[round(x*f) for x in y]
    assert lo0==lo1 and q0==q1
    return c+lo0,c+q0


def encode(v):
    e=boxexp(v)
    a,b=map(lambda x:round(x*P2(FB-e)),v)
    assert a==b
    if a==1<<(FB+1):
        a>>=1
        e+=1
    assert -12<=e<=-2 and 1<<FB<=a<1<<(FB+1)
    return ((e+12)<<FB)|(a-(1<<FB))


def decode(w):
    assert 0<=w<1<<31
    e=(w>>FB)-12
    m=(1<<FB)+(w&((1<<FB)-1))
    return m*P2(e-FB),P2(e-FB-1)


def cubic_bound(A,E,M,t):
    # t is exact raw r/2, M is in D units. |t-tanh(t)| <= |t|^3/3.
    c=M+(1-2*M)*(A+E)
    return E*(1+(1-2*M)*abs(t))+c*abs(t)**3/3


def fold(A,M,t):
    return A-M-(A+M-2*A*M)*t


def dump(n,v):
    (HERE/n).write_bytes((json.dumps(v,indent=2)+"\n").encode("utf-8"))
