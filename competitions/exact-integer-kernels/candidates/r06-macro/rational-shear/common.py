"""Fixed rational-shear geometry and local read-only bindings."""
from fractions import Fraction as F
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
FWD=HERE.parent/"shared-forward/forward.py"
sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location("shear_frozen_helper",FWD)
t=importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)
SHA=t.sha

SIGN,M=1<<31,1<<23
XL,XH=0x40000000,0x40800000  # common input exponent e=1
EY=-4
Y0=((126+EY)<<23)
A,B=7,2
H=F(1,1<<22)     # natural raw step in this binade
U=1<<(23-EY)      # output ULP scale
P2=lambda e:F(2)**e

# All cuts compare exp(+z) to a rational. The second cut trims a possible
# exact rounded output into the next binade, not every output threshold.
CUTS=(("d_upper",F(8)),("strict_rounded_binade",F(1<<28,(1<<25)-1)),
      ("derivative_match",F(64,7)),("d_lower",F(32,3)))


def hx(w):
    return f"{w:08x}"


def x(w):
    return 2+(w-XL)*H


def sround(box):
    a,b=map(round,box)
    assert a==b,box
    return a


def s_floor(box):
    l,h=(z//1 for z in box)
    assert l==h,box
    return l


def dump(n,d):
    (HERE/n).write_bytes((json.dumps(d,indent=2)+"\n").encode("utf-8"))
