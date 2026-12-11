"""One frozen raw-indexed Gal tangent shape. No fit on reference or dev words."""
import gzip
import importlib.util
from fractions import Fraction as F
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
FWD=HERE.parent/"shared-forward/forward.py"
sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location("gal_frozen_helpers",FWD)
t=importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)
SHA=t.sha

FIRST,END=0xbd000000,0xc1000000  # -2^-5 through -8, excluding -8
B,P=15,16  # Raw row bits, short significand fractional bits.
N=1<<B
H=N//2
A0,A1=H-128,H+127
NR=(END-FIRST)//N
EA=-12  # First of the twelve possible negative-exp output exponents.
EPS=F(1,16)  # Absolute in native output ULPs, <=2^-27 relative.
Q=96       # Offline directional arithmetic only.
S=1<<Q
P2=lambda e:F(2)**e


def hx(w):
    return f"{w:08x}"


def raw_exp(w):
    return ((w>>23)&255)-127


def mag(w):
    return ((w&0x7fffff)+(1<<23))*P2(raw_exp(w)-23)


def points(base):
    assert FIRST<=base<END and (base-FIRST)%N==0
    return range(base+A0,base+A1+1)


def guess(ey,m,j,at,e):
    """Exact rational value of the packed one-product predictor in output ULPs."""
    return F(m<<(23-P)) + m*(at-j)*P2(e-P)


def rank_to_word(ey,n):
    return ((ey+126)<<23)+n


def expect_rank(ey,interval,unit):
    lo,hi=interval
    lo,hi=round(F(lo,unit)),round(F(hi,unit))
    assert lo==hi
    return rank_to_word(ey,lo)


def dump(name,value):
    raw=(json.dumps(value,indent=2)+"\n").encode("utf-8")
    (HERE/name).write_bytes(raw)
    return SHA(raw)


def archive(name,seq):
    raw="".join(json.dumps(v,separators=(",",":"))+"\n" for v in seq).encode("ascii")
    gz=gzip.compress(raw,mtime=0)
    (HERE/name).write_bytes(gz)
    return {"rows":len(seq),"raw_sha256":SHA(raw),"gzip_sha256":SHA(gz)}


def load():
    b=(HERE/"screen.json").read_bytes()
    z=json.loads(b)
    for n,d in z["sources_sha256"].items():
        assert SHA((HERE/n).read_bytes())==d,n
    p=(HERE/"row-ledger.jsonl.gz").read_bytes()
    assert SHA(p)==z["rows"]["gzip_sha256"]
    r=gzip.decompress(p)
    assert SHA(r)==z["rows"]["raw_sha256"]
    rows=list(map(json.loads,r.splitlines()))
    assert len(rows)==NR==z["rows"]["rows"]
    tbl=(HERE/"aligned-rows.u32le").read_bytes()
    assert len(tbl)==4*NR and SHA(tbl)==z["layout"]["table_sha256"]
    return z,rows,tbl,SHA(b)
