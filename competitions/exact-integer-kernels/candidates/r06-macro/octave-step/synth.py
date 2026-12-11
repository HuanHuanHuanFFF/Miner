"""Fold signed binades with an integer period; prove the drift and both products."""
from decimal import Decimal, localcontext
from fractions import Fraction as F
from hashlib import sha256
from importlib import util
import json
from math import comb
from pathlib import Path
import struct

HERE=Path(__file__).resolve().parent
M,S,Q,T,D=1<<23,1<<31,1<<14,1<<15,5814540
LO=127*M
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


def unique(pair):
    a,b=pair
    assert a==b
    return a


def box(z,op="exp"):
    with localcontext() as ctx:
        ctx.prec=91
        x=Decimal(z.numerator)/Decimal(z.denominator)
        assert F(x)==z
        y=getattr(x,op)()
        return F(y.next_minus()),F(y.next_plus())


def axis():
    d=sorted(D-M*r for r in box(F(2),"ln"))
    assert 0<d[0]<d[1]<F(1,46)
    over=max(abs(v-F(1047,65536)) for v in d)*46
    assert over<F(1,15000)
    assert 65535*47274+(1<<25)<2*S
    runs=[]
    for i in range(2048,65536):
        u=(i*47274+(1<<25))>>26
        a,b=(i<<12)-D*u,((i+1)<<12)-1-D*u
        if not runs or runs[-1][0]!=u:
            runs.append([u,a,b])
        else:
            assert a==runs[-1][2]+1
            runs[-1][2]=b
    assert [v[0] for v in runs]==list(range(1,47))
    spans=[(l,h) for _,l,h in runs]+[(-h-1,-l-1) for _,l,h in runs]
    assert all(-45<=l>>16<=h>>16<=44 for l,h in spans)
    assert max(abs(v) for p in spans for v in p)+1 < M*box(F(2),"ln")[0]
    drift=max(abs(k*x-F(1,2)) for k in (1,46) for x in d)
    assert drift<F(1,2)
    return {"delta_scaled_1e18":[int(d[0]*10**18),1+int(d[1]*10**18)],
            "max_d_nano":1+int(drift*10**9),"drift_gap_nano":1+int(over*10**9),
            "R":[min(l for l,h in spans),max(h for l,h in spans)],
            "max_abs_h":max(abs(k*1047-32768) for k in (1,46)),
            "blocks":runs},drift,over


def polynomial(vals):
    # Sup norm of one cubic with exact rational coefficients on [-1,1].
    # Sixteen subintervals, endpoint values and the two cubic Bezier controls.
    a,b,c,d=vals
    def p(x):
        return a+x*(b+x*(c+x*d))
    def slope(x):
        return b+x*(2*c+3*d*x)
    def hull(i):
        x,y=F(i,8),F(i+1,8)
        yield p(x)
        yield p(x)+slope(x)/24
        yield p(y)-slope(y)/24
        yield p(y)
    return max(abs(v) for i in range(-8,8) for v in hull(i))


def cell(j,limits,drift,gap):
    E=int(j>=0)-1
    off=(126+E)*M
    center=F((2*j+1)*2*T+1,2*M)
    scale=Q*(M>>E if E>=0 else 2*M)
    Y=[y*scale for y in box(center)]
    def coeff(y):
        return (y,y/256,y/(2*256**2),y/(6*256**3))
    terms=list(map(coeff,Y))
    w=unique(round((a+3*c/4)*256/T+F(1,2)) for _,a,b,c in terms)
    A,C=divmod(w,256)
    assert 0<A<32768
    nominal=unique(round(y/Q)+off-131072 for y in Y)
    H=65536*round(F(nominal-A,65536))+A
    B=C+256*unique(round((y+(b-64*A)/2+Q*(off-H)+9216+F(1,2)-C)/256)
                   for y,a,b,c in terms)
    # Subtract the exact centered model, so the linear, cubic and constant
    # residues are not charged independently at incompatible t's.
    def residual(record):
        y,a,b,c=record
        return [y+Q*(off-H)+9216+F(1,2)-B,a-T*(A+(C-F(1,2))/256),b-64*A,c]
    uniform=max(polynomial(residual(row)) for row in terms)
    high=box(center+F(1,256))[1]*scale
    tail=high/(24*256**4)
    lp=box(center-F(2*T+1,2*M))[0]
    hp=box(center+F(2*T+1,2*M))[1]
    slope_err=max(abs(y*scale/M-A) for y in (lp,hp))
    # floor((v+floor(A*h/256))/256) = floor(v/256+A*h/65536).
    costs=[uniform,tail,drift*slope_err,A*gap,F(64),F(1,2)]
    bound=sum(costs)
    m=A*T
    v=(C+(m+65535)//65536)*T
    ah=A*limits["max_abs_h"]
    n=v+(ah+255)//256
    radius=m+(n+255)//256
    limits32=[m,v,ah,n]
    assert max(limits32)<S and 0<B-radius<B+radius<2*S
    valid=bound<1024
    row={"j":j,"live":valid,"max_abs":limits32,"p":[B-radius,B+radius],
         "cost_micro":[int(x*10**6)+1 for x in costs],"bound_micro":int(bound*10**6)+1}
    return (H,B) if valid else (0,0),row


def build():
    limits,d,gap=axis()
    cells,rows=zip(*(cell(j,limits,d,gap) for j in range(-45,45)))
    blob=b"".join(struct.pack("<II",*r) for r in cells)
    text=("static const struct cell bank[90] = {\n"+"".join("  {%du,%du},\n"%r for r in cells)+"};\n").encode("ascii")
    assert len(blob)==720
    return blob,text,{"plan":sha("PLAN.md"),"generator":sha("synth.py"),"bin":digest(blob),
                      "inc":digest(text),"limits":limits,"live":sum(r["live"] for r in rows),
                      "max_bound_micro":max(r["bound_micro"] for r in rows),"rows":list(rows)}


if __name__=="__main__":
    binary,source,proof=build()
    (HERE/"bank.bin").write_bytes(binary)
    (HERE/"bank.inc").write_bytes(source)
    save("design.json",proof)
    print(proof["limits"]["R"],proof["max_bound_micro"],proof["live"])
