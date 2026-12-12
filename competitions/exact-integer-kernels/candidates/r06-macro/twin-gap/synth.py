"""One packed derivative word and one biased complement for three signed charts."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from importlib import util
import json
from math import ceil, factorial
from pathlib import Path
import struct

HERE=Path(__file__).resolve().parent
BASE=0x3f8f8000
M,T,S,Q=1<<23,32768,1<<31,1<<33
ARCH=("rv32im","thumbv6m")
FN=("sigmoid","tanh")
N=496


def digest(b):
    return sha256(b).hexdigest()


def sha(n):
    return digest((HERE/n).read_bytes())


def save(n,v):
    (HERE/n).write_bytes((json.dumps(v,indent=2)+"\n").encode())


def helper(n):
    p=HERE.parent/n
    assert sha(p)=={"payload-base/synth.py":"24f59e1fd35aa11e711ad0276d369a7016e02eab4bb66a7c60ad1bdfa6e23d0c",
                    "octave-step/synth.py":"de22da15244d6ec240dca96eaa9f7164286e0845ff03354a67bcfe81ab1735ca"}[n]
    s=util.spec_from_file_location("shared",p)
    h=util.module_from_spec(s)
    s.loader.exec_module(h)
    return h


def sigmoid(x):
    # Return D/Q, using the direct positive-exponential denominator.
    R=1<<160
    y=c=R
    assert 0<x<16 and 2*R<16**40*factorial(40)
    for j in range(1,40):
        c=c*x.numerator//(256*j*x.denominator)
        y+=c
    u=y+79
    for _ in range(8):
        y,u=y*y//R,-(-u*u//R)
    k=1<<110
    return F(R*k//(R+u),k),F(-(-R*k//(R+y)),k)


def cell(i,hull):
    w=BASE+(2*i+1)*T
    e=w//M-127
    row={"i":i,"center":w,"e":e}
    def drop(why):
        return (0,0),row|{"kind":why}
    if w%M==0:
        return drop("seam")
    dx=F(2)**(e-23)
    z=(M+w%M)*dx
    h=T*dx
    left=sigmoid(z+h)[0]
    top=sigmoid(z-h)[1]
    # For D<1/4, sigmoid+ and tanh each use one constant output grid.
    assert 0<left<top<F(1,4)
    y0,y1=sigmoid(z)
    y=(y0+y1)/2
    t=y*(1-y)
    c0=Q*y
    c1=-Q*h*t
    c2=Q*h*h*t*(1-2*y)/2
    c3=-Q*h**3*t*(1-6*t)/6
    slope=(c1+3*c3/4)/T
    a=round(-slope)
    g=round(c2*S/(32*T*T))
    if not 0<=a<256 or not 0<=g<2048:
        return drop("bits")
    l=32*g
    low=g*256+a
    b=low+(1<<19)*round(((slope+a)*S+32768-low)/(1<<19))
    c=round(c0+(c2-F(l*T*T,S))/2+F(321,2))
    bound=abs(b)+l*T
    v=ceil(F(bound,65536))
    product=v*T
    span=a*T+ceil(F(product,32768))
    row.update(b=b,l=l,a=a,max_abs=[bound,product],p=[c-span,c+span])
    if bound>=S or product>=S or c-span<=0 or c+span+128>=2*S:
        return drop("width")
    assert (b%256,(b>>3)&65504)==(a,l)
    # Cubic residual with actual quantized coefficients; at the endpoints
    # rounding a uniform error into C gives a smaller max than summing norms.
    diff=[c0+F(321,2)-c,c1+T*a-F(T*(b-32768),S),c2-F(l*T*T,S),c3]
    fit=hull(diff)
    # f''''=t*(1-2y)*(1-12t) ; t>=0, t<=top, |1-12t|<=2.
    tail=Q*h**4*top/12
    # All derivatives through third have Lipschitz constant <32 as
    # polynomials in y on [0,1/4]; bound the tiny width at the midpoint.
    err=fit+tail+128*Q*(y1-y0)+1
    row.update(fit_micro=ceil(fit*10**6),tail_micro=ceil(tail*10**6),radius=ceil(err*10**6))
    if err>=32:
        return drop("precision")
    return (b%(2*S),c),row|{"kind":"live"}


def build():
    hull=helper("octave-step/synth.py").polynomial
    cells,proof=zip(*(cell(i,hull) for i in range(N)))
    blob=b"".join(struct.pack("<II",*r) for r in cells)
    text=(f"static const struct pair bank[{N}] = {{\n"+"".join("  {%du,%du},\n"%r for r in cells)+"};\n").encode()
    return blob,text,{"driver":sha("synth.py"),"plan":sha("PLAN.md"),"bank":digest(blob),"inc":digest(text),
                      "stats":[dict(Counter(v["kind"] for v in proof if v["e"]==e)) for e in range(4)],
                      "peak":max(v["radius"] for v in proof if v["kind"]=="live"),"rows":list(proof)}


if __name__=="__main__":
    b,c,d=build()
    (HERE/"bank.bin").write_bytes(b)
    (HERE/"bank.inc").write_bytes(c)
    save("design.json",d)
    print(d["stats"],d["peak"])
