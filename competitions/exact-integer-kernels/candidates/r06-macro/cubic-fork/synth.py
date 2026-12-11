"""Quantize an affine-accumulator times affine-curvature cubic with two nested floors."""
from collections import Counter
from decimal import Decimal,localcontext
from fractions import Fraction as F
from hashlib import sha256
from importlib import util
import json
from math import factorial
from pathlib import Path
import struct

HERE=Path(__file__).resolve().parent
S,M,Q,T,R=1<<31,1<<23,1<<11,65536,1<<22
BASE=125*M
ARCH=("rv32im","thumbv6m")
FN=("exp","sigmoid","tanh")


def digest(raw):
    return sha256(raw).hexdigest()


def sha(n):
    return digest((HERE/n).read_bytes())


def save(n,d):
    (HERE/n).write_bytes((json.dumps(d,indent=2)+"\n").encode())


def helper(n):
    p=HERE.parent/n
    assert sha(p)=={"payload-base/synth.py":"24f59e1fd35aa11e711ad0276d369a7016e02eab4bb66a7c60ad1bdfa6e23d0c",
                    "octave-step/synth.py":"de22da15244d6ec240dca96eaa9f7164286e0845ff03354a67bcfe81ab1735ca"}[n]
    spec=util.spec_from_file_location("adjunct",p)
    lib=util.module_from_spec(spec)
    spec.loader.exec_module(lib)
    return lib


def base():
    return helper("payload-base/synth.py")


def image(g,x):
    with localcontext() as ctx:
        ctx.prec=74
        u=Decimal(x.numerator)/Decimal(x.denominator)
        assert F(u)==x
        z=(2*u if g==4 else u).exp()
        project=(lambda z:z,lambda z:1/z,lambda z:z/(1+z),lambda z:1/(1+z),lambda z:(z-1)/(z+1))[g]
        ys=sorted(project(F(v)) for v in (z.next_minus(),z.next_plus()))
    # Outward dyadic simplification leaves plenty of headroom in all coefficients.
    K=1<<112
    return [F(ys[0]*K//1,K),F(-(-ys[1]*K//1),K)]


def polys(g):
    if g<2:
        return [[0,(-1 if g else 1)**i] for i in range(5)]
    if g==4:
        return [[0,1],[1,0,-1],[0,-2,0,2],[-2,0,8,0,-6],[0,16,0,-40,0,24]]
    z=[[0,1],[0,1,-1],[0,1,-3,2],[0,1,-7,12,-6],[0,1,-15,50,-60,24]]
    return [[v*(-1 if g==3 and i%2 else 1) for v in row] for i,row in enumerate(z)]


def bounds(g,start):
    delta=F(2)**((start>>23&255)-127)/M
    x=(M+start%M+T)*delta
    r=delta*T
    edges=image(g,x-r)+image(g,x+r)
    span=[min(edges),max(edges)]
    def exponent(v):
        return next(k for k in range(-9,5) if F(2)**k<=v<F(2)**(k+1))
    E=exponent(span[0])
    if E!=exponent(span[1]):
        return E,None
    mid=image(g,x)
    out=[]
    for i,p in enumerate(polys(g)):
        intervals=mid if i<4 else span
        vals=[]
        for k in (0,1):
            y=sum(c*intervals[k if c>=0 else 1-k]**j for j,c in enumerate(p))
            vals.append(y*F(2)**(34-E)*r**i/factorial(i))
        assert vals[0]<=vals[1]
        out.append(vals)
    return E,out


def cell(g,i,hull):
    w=BASE+(g%2)*S+2*T*i
    E,ys=bounds(g,w)
    r={"g":g,"start":w,"E":E}
    def drop(why):
        return (0,0,0,0),r|{"kind":why}
    if not ys:
        return drop("seam")
    y,p1,p2,p3=[(x[0]+x[1])/2 for x in ys[:4]]
    A=round(p1/T)
    if not A:
        return drop("slope")
    L=A*T
    d=round(p3*R/L)
    off=(126+E)*M
    U=4096
    for _ in range(3):
        coeff=(p2*R-(U-4096)*d)/L
        C=round(coeff+F(1,2)-F(d,T))*T+d
        c=F(C,T)-F(1,2)
        if c==0:
            return drop("curvature")
        ideal=4096+R*(p1-L+F(d,2048))/c
        intercept=y+Q*off+1152+c/2048+F(1,2)
        H=round((intercept-ideal)/Q)
        U=round(intercept)-Q*H
    B=(U-A*(w+T))%(2*S)
    assert (B+A*(w+T))%(2*S)==U%(2*S)
    if not -32768<=d<32768:
        return drop("field")
    ub=abs(U)+abs(L)
    vb=((ub+8191)//8192)*T
    nb=abs(C)+abs(d)*T
    vm=(vb+32767)//32768
    nm=(nb+65535)//65536
    pb=vm*nm
    safe=[ub,vb,nb,pb,ub+(pb+1023)//1024]
    r.update(U=U,limits=safe,d=d)
    if max(safe)>=S or not 0<H<S:
        return drop("width")
    model=[U-c/2048-F(1,2)+Q*(H-off)-1152,
           L+(U-4096)*c/R-F(d,2048),F((U-4096)*d,R)+L*c/R,F(L*d,R)]
    radius=hull([v-t for v,t in zip((y,p1,p2,p3),model)])
    # Actual v differs by at most 1/2 + (1/2)*65536/32768.
    # Bound vn - v0*n0 by (v-v0)n0 + (n-n0)v, avoiding a cross term.
    costs=[radius,sum((b-a)/2 for a,b in ys[:4]),max(map(abs,ys[4])),
           F(3,2048)*(abs(c)+abs(d)),F(vm,2048),F(1,2)]
    bound=sum(costs)
    r.update(costs_micro=[int(e*10**6)+1 for e in costs],bound_micro=int(bound*10**6)+1)
    if bound>=128:
        return drop("accuracy")
    return (A%(2*S),B,H,C),r|{"kind":"live"}


def build():
    hull=helper("octave-step/synth.py").polynomial
    rows=[]
    table=[]
    by=[]
    for g in range(5):
        for i in range(192):
            v,p=cell(g,i,hull)
            rows.append(p)
            table.append(v)
        by.append(dict(Counter(v["kind"] for v in rows[-192:])))
    blob=b"".join(struct.pack("<IIIi",*v) for v in table)
    src=("static const struct entry bank[960] = {\n"+"".join("  {%du,%du,%du,%d},\n"%v for v in table)+"};\n").encode()
    return blob,src,{"driver":sha("synth.py"),"plan":sha("PLAN.md"),"data":digest(blob),"inc":digest(src),
                     "by_chart":by,"max_live_micro":max(r["bound_micro"] for r in rows if r["kind"]=="live"),"rows":rows}


if __name__=="__main__":
    b,c,d=build()
    (HERE/"bank.bin").write_bytes(b)
    (HERE/"bank.inc").write_bytes(c)
    save("design.json",d)
    print(d["by_chart"],d["max_live_micro"])
