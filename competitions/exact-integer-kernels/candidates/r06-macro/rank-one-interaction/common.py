"""The frozen 3/3/17 raw split and directed interval helpers."""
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
spec=importlib.util.spec_from_file_location("rank_one_frozen",FWD)
t=importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)
SHA=t.sha

LO,HI,SIGN=0x3d000000,0x41000000,1<<31
M,L=8,1<<17
W=M*L
LANES=("exp+","exp-","sigmoid+","sigmoid-","tanh")
X=0x40a00000                  # first selected diagnostic row at z=5
U=1<<31                      # exp- output binade e_y=-8
H=F(1,1<<21)                 # raw step at z=5
P2=lambda e:F(2)**e


def hx(w):
    return f"{w:08x}"


def raw(l,w):
    return w-0x800000 if l=="tanh" else w|SIGN if l.endswith("-") else w


def x(w):
    return ((w&0x7fffff)+(1<<23))*P2((w>>23)-150)


def e_real(z):
    n=z.numerator.bit_length()-z.denominator.bit_length()
    return n-(z<P2(n))


@lru_cache(None)
def box(z):
    with localcontext(prec=84):
        d=Decimal(z.numerator)/Decimal(z.denominator)
        assert F(d)==z
        y=d.exp()
        return F(y.next_minus()),F(y.next_plus())


def val(f,ab):
    a,b=ab
    if f=="exp+":
        return a,b
    if f=="exp-":
        return 1/b,1/a
    lo,hi=1/(1+b),1/(1+a)
    if f=="sigmoid-":
        return lo,hi
    if f=="sigmoid+":
        return 1-hi,1-lo
    assert f=="tanh"
    return 1-2*hi,1-2*lo


def ri(b):
    a,c=map(round,b)
    assert a==c,b
    return a


def scale(v,a):
    return tuple(sorted(v*x for x in a))


def sub(a,b):
    return a[0]-b[1],a[1]-b[0]


def mul(a,b):
    p=[v*w for v in a for w in b]
    return min(p),max(p)


def span(a,e):
    return a[0]-e,a[1]+e


def gap(a,b):
    return max(a[0],b[0])-min(a[1],b[1])


def diff(q):
    a,b,c,d=q
    return a-b-c+d


def mbox(q):
    a,b,c,d=q
    l=sub(a,b)
    h=sub(d,c)
    return l[0]+h[0],l[1]+h[1]


def text(a):
    return list(map(str,a))


def dump(n,d):
    (HERE/n).write_bytes((json.dumps(d,indent=2)+"\n").encode("utf-8"))


def archive(n,rows):
    a="".join(json.dumps(q,separators=(",",":"))+"\n" for q in rows).encode("ascii")
    b=gzip.compress(a,mtime=0)
    (HERE/n).write_bytes(b)
    return {"rows":len(rows),"raw_sha256":SHA(a),"gzip_sha256":SHA(b)}


def unpack(n,d):
    b=(HERE/n).read_bytes()
    assert SHA(b)==d["gzip_sha256"]
    a=gzip.decompress(b)
    assert SHA(a)==d["raw_sha256"]
    s=list(map(json.loads,a.splitlines()))
    assert len(s)==d["rows"]
    return s
