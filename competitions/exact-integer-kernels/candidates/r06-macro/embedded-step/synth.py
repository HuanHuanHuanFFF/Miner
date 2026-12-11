"""Generate an eight-byte exp row with a signed slope and a displaced intercept."""
from collections import Counter
from decimal import Decimal,localcontext
from fractions import Fraction as F
from hashlib import sha256
from importlib import util
import json
from pathlib import Path
import struct

HERE=Path(__file__).resolve().parent
Q=1<<14
T=1<<15
S=1<<31
LO=0xbf800000
MODES=("unit","axis")
ARCH=("rv32im","thumbv6m")


def digest(raw):
    return sha256(raw).hexdigest()


def sha(p):
    return digest((HERE/p).read_bytes())


def save(n,obj):
    (HERE/n).write_bytes((json.dumps(obj,indent=2)+"\n").encode())


def parent():
    path=HERE.parent/"payload-base/synth.py"
    assert sha(path)=="24f59e1fd35aa11e711ad0276d369a7016e02eab4bb66a7c60ad1bdfa6e23d0c"
    spec=util.spec_from_file_location("baseline",path)
    h=util.module_from_spec(spec)
    spec.loader.exec_module(h)
    return h


def exp(z):
    with localcontext() as c:
        c.prec=96
        a=Decimal(z.numerator)/Decimal(z.denominator)
        assert F(a)==z
        y=(-a).exp()
        return F(y.next_minus()),F(y.next_plus())


def same(pair):
    a,b=pair
    assert a==b
    return a


def exponent(v):
    return next(e for e in range(-1,-9,-1) if v>=F(2)**e)


def cell(i):
    x=F(257+2*i,256)
    step=F(1,256)
    l,h=exp(x+step)[0],exp(x-step)[1]
    E=exponent(l)
    raw=LO+(i<<16) if i<128 else 0xc0000000+((i-128)<<15)
    result={"i":i,"first":raw,"out_exp":E}
    if E!=exponent(h):
        return (0,0),result|{"kind":"seam"}
    Y=[z*(1<<(37-E)) for z in exp(x)]
    P1=[-v/256 for v in Y]
    P2=[v/(2*256**2) for v in Y]
    P3=[-v/(6*256**3) for v in Y]
    linear=[v+3*b/4 for v,b in zip(P1,P3)]
    # The correction uses -floor(m/65536), centered at -m/65536+1/2.
    k=same(round(256*z/T-F(1,2)) for z in linear)
    a,c=divmod(k,256)
    assert -32768<=a<0
    offset=(126+E)<<23
    nominal=same(round(y/Q)+offset-131072 for y in Y)
    H=round(F(nominal-(a%65536),65536))*65536+(a%65536)
    d2=[v+64*a for v in P2]
    target=[y+z/2+Q*(offset-H)+Q//2+1024+F(1,2) for y,z in zip(Y,d2)]
    B=256*same(round((v-c)/256) for v in target)+c
    width=abs(a)*T
    term=(c+(width+65535)//65536)*T
    radius=width+(term+255)//256
    errors=[max(abs(z-B) for z in target),
            max(abs(z-T*(F(k,256)+F(1,512))) for z in linear),
            max(map(abs,d2))/2,max(map(abs,P3))/4,
            h*(1<<(37-E))/(24*256**4),F(64),F(1,2)]
    total=sum(errors)
    result.update({"a":a,"c":c,"max_abs_m":width,"max_abs_second":term,
                   "bound_microticks":int(total*10**6)+1,"p":[B-radius,B+radius],
                   "error_terms_micro":[int(v*10**6)+1 for v in errors]})
    if not (width<S and term<S and 0<B-radius<B+radius<2*S):
        reason="width"
    elif total>=1024:
        reason="precision"
    else:
        reason="live"
    return ((H,B) if reason=="live" else (0,0)),result|{"kind":reason}


def build():
    cells,proof=zip(*(cell(i) for i in range(384)))
    data=b"".join(struct.pack("<II",*row) for row in cells)
    text=("static const struct cell bank[384] = {\n"+
          "".join("  {%du,%du},\n"%row for row in cells)+"};\n").encode("ascii")
    return data,text,list(proof)


if __name__=="__main__":
    b,c,ps=build()
    for n,t in (("bank.bin",b),("bank.inc",c)):
        (HERE/n).write_bytes(t)
    counts=dict(Counter(r["kind"] for r in ps))
    maximum=max(r["bound_microticks"] for r in ps if r["kind"]=="live")
    save("design.json",{"driver":sha("synth.py"),"plan":sha("PLAN.md"),"table":digest(b),"source":digest(c),
                        "counts":counts,"max_microticks":maximum,"rows":ps})
    print(counts,maximum)
