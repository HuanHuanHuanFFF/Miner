"""Fixed 4/9/10 raw shape and exact interval/read-only reference bindings."""
from decimal import Decimal,localcontext
from fractions import Fraction as F
from functools import lru_cache
import gzip
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
FWD=HERE.parent/"shared-forward/forward.py"
sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location("overlap_frozen_helper",FWD)
t=importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)
SHA=t.sha

SIGN=1<<31
LO,HI=0x3d000000,0x41000000
HB,MB,LB=4,9,10
ROWS=1<<HB
M,L=(1<<MB),(1<<LB)
N=M*L
DM,DL=128,512
LANES=("exp+","exp-","sigmoid+","sigmoid-","tanh")
P2=lambda e:F(2)**e


def hx(w):
    return f"{w:08x}"


def e_in(w):
    return (w>>23)-127


def h_in(w):
    return (w>>19)&15


def selectors(w):
    h=h_in(w)
    return (h>>3,h&1)


def coord(w):
    assert LO<=w<=HI and not w&SIGN
    return ((w&0x7fffff)+(1<<23))*P2(e_in(w)-23)


def raw(l,w):
    if l=="tanh":
        return w-0x00800000
    return w|SIGN if l.endswith("-") else w


def exponent(x):
    e=x.numerator.bit_length()-x.denominator.bit_length()
    return e-(x<P2(e))


@lru_cache(None)
def expbox(x):
    with localcontext(prec=82):
        v=Decimal(x.numerator)/Decimal(x.denominator)
        assert F(v)==x
        y=v.exp()
        return F(y.next_minus()),F(y.next_plus())


def val(l,a):
    y,z=a  # positive interval for exp(+z)
    if l=="exp+":
        return y,z
    if l=="exp-":
        return 1/z,1/y
    d,E=1/(1+z),1/(1+y)
    if l=="sigmoid-":
        return d,E
    if l=="sigmoid+":
        return 1-E,1-d
    assert l=="tanh"
    return 1-2*E,1-2*d


def rank(a,ey=None):
    e0,e1=map(exponent,a)
    assert e0==e1 and (ey is None or ey==e0)
    x,y=map(lambda x:round(x*P2(23-e0)),a)
    assert x==y
    return ((126+e0)<<23)+x


def sample(l,w,m,lw,ref=(0,0),exp=expbox,ey=None):
    i=(M-1-m) if ref[0] else m
    j=(L-1-lw) if ref[1] else lw
    p=w+i*L+j
    return raw(l,p),rank(val(l,exp(coord(p))),ey)


def mixed(ys):
    a,b,c,d=ys
    return a-b-c+d


def text(a):
    return list(map(str,a))


def dump(n,r):
    (HERE/n).write_bytes((json.dumps(r,indent=2)+"\n").encode("utf-8"))


def archive(n,records):
    r="".join(json.dumps(v,separators=(",",":"))+"\n" for v in records).encode("ascii")
    g=gzip.compress(r,mtime=0)
    (HERE/n).write_bytes(g)
    return {"rows":len(records),"raw_sha256":SHA(r),"gzip_sha256":SHA(g)}


def unpack(n,meta):
    p=(HERE/n).read_bytes()
    assert SHA(p)==meta["gzip_sha256"]
    r=gzip.decompress(p)
    assert SHA(r)==meta["raw_sha256"]
    a=[json.loads(v) for v in r.splitlines()]
    assert len(a)==meta["rows"]
    return a
