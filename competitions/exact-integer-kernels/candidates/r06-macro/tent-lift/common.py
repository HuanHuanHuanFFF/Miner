"""Frozen shape and exact rational interval arithmetic, not a target kernel."""
from fractions import Fraction as F
import gzip
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
FWD=HERE.parent/"shared-forward/forward.py"
sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location("tent_frozen_helper",FWD)
t=importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)
SHA=t.sha

SIGN=1<<31
LO,HI=0x3d000000,0x41000000
B,L,G=17,9,7
N=1<<B
CELL=N>>L
BASE=0xc0800000
EPS=F(1,16)
P2=lambda e:F(2)**e


def hx(w):
    return f"{w:08x}"


def e_in(w):
    return ((w>>23)&255)-127


def x_at(w,j=0):
    return (-1 if w&SIGN else 1)*((w&0x7fffff)+(1<<23)+j)*P2(e_in(w)-23)


def e_real(x):
    s=x.numerator.bit_length()-x.denominator.bit_length()
    return s-(x<P2(s))


def ib(n):
    return F(n),F(n)


def add(a,b):
    return a[0]+b[0],a[1]+b[1]


def sm(k,a):
    return tuple(sorted((k*a[0],k*a[1])))


def sub(a,b):
    return add(a,sm(-1,b))


def mul(a,b):
    r=[x*y for x in a for y in b]
    return min(r),max(r)


def div(a,b):
    assert b[0]>0
    return mul(a,(1/b[1],1/b[0]))


def ab(a):
    l,h=a
    return max(0,l,-h),max(abs(l),abs(h))


def lerp(a,b,z):
    return add(sm(1-z,a),sm(z,b))


def touch(a,b):
    return max(a[0],b[0])<=min(a[1],b[1])


def ri(a):
    l,h=map(round,a)
    assert l==h,a
    return l


def text(a):
    return list(map(str,a))


def word(a,ey=-6):
    return hx(((126+ey)<<23)+ri(a))


def phase_grid_dist(a,h):
    n=ri(sm(1/h,a))
    return ab(sub(a,ib(n*h)))


def dump(n,v):
    (HERE/n).write_bytes((json.dumps(v,indent=2)+"\n").encode("utf-8"))


def archive(n,seq):
    b="".join(json.dumps(v,separators=(",",":"))+"\n" for v in seq).encode("ascii")
    g=gzip.compress(b,mtime=0)
    (HERE/n).write_bytes(g)
    return {"raw_sha256":SHA(b),"gzip_sha256":SHA(g),"rows":len(seq)}


def unarchive(n,d):
    g=(HERE/n).read_bytes()
    assert SHA(g)==d["gzip_sha256"]
    b=gzip.decompress(g)
    assert SHA(b)==d["raw_sha256"]
    r=list(map(json.loads,b.splitlines()))
    assert len(r)==d["rows"]
    return r
