"""Co-quantize the second and third derivatives on a single modular lift."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from importlib import util
from math import ceil, factorial
from pathlib import Path
import json
import struct

HERE=Path(__file__).resolve().parent
M,N,S=1<<23,1<<18,1<<31
BASE=125*M
LO=BASE-N//2
ARCH=("rv32im","thumbv6m")
FN=("exp","sigmoid","tanh")
K=(0x3b800000,0x3c000000,0x3d800000)


def digest(b):
    return sha256(b).hexdigest()


def sha(p):
    return digest((HERE/p).read_bytes())


def save(n,v):
    (HERE/n).write_bytes((json.dumps(v,indent=2)+"\n").encode())


def helper():
    p=HERE.parent/"schwarz-flow/solve.py"
    assert sha(p)=="160460d70f0bc814561122b5196648ff78d54865a979809a049cd4cf44390119"
    s=util.spec_from_file_location("common_schwarz",p)
    h=util.module_from_spec(s)
    s.loader.exec_module(h)
    return h


def cell(g,i,h,image):
    w=BASE+i*N
    f=g//2
    Q=32<<f
    e=i//32-2
    z=F(2)**e*(M+w%M)/M
    width=F(2)**e/32
    record={"g":g,"center":w+(g%2)*S,"e":e}
    def reject(reason):
        return (0,0,0),record|{"kind":reason}
    if not i%32:
        return reject("input")
    endpoints=image(g,z-width/2)+image(g,z+width/2)
    y0,y1=min(endpoints),max(endpoints)
    E=next(k for k in range(-9,7) if F(2)**k<=y0<F(2)**(k+1))
    if y1>=F(2)**(E+1):
        return reject("output")
    center=image(g,z)
    scale=M*Q*F(2)**(-E)
    parts=[]
    for j,poly in enumerate(h.derivatives(g)):
        interval=(y0,y1) if j==5 else center
        terms=h.bounds(list(map(F,poly)),*interval)
        parts.append([v*scale*width**j/factorial(j) for v in terms])
        if j==5:
            break
    T=[(l+u)/2 for l,u in parts[:5]]
    T[0]+=Q*((126+E)*M-K[f])
    remainder=sum((u-l)/2**(j+1) for j,(l,u) in enumerate(parts[:5]))+max(map(abs,parts[5]))/32
    c=round(T[3]/8)
    if not -4096<=c<=4095:
        return reject("third")
    # t^4 -> t^2/4 - 1/128. Force the low 13 bits of B, not the
    # nominal rounded curvature, then center the remaining quadratic.
    ideal=T[2]+T[4]/4
    B=c+8192*round((ideal*1024-c)/8192)
    b=F(B,1024)
    assert (B+4096)%8192-4096==c
    # Both inner floors have mean offset -1/2, one is carried into
    # the quadratic and one into the first-order coefficient.
    b-=F(1,2048)
    A=round(T[1]+F(1,2)+3*(T[3]-8*c)/16)
    H=Q//16
    bias=Q//2+H
    P=round(T[0]+bias-T[4]/128+(ideal-b)/8)
    V=abs(B)+abs(c)*4096
    U=abs(A)+(V+2047)//2048
    R=(U+1)//2
    record.update(E=E,c=c,vu=[V,U],p=[P-R,P+R])
    if max(V,U)>=S or not 0<P-R<P+R<2*S:
        return reject("range")
    diff=[T[0]+bias-P,T[1]+F(1,2)-A,T[2]-b,T[3]-8*c,T[4]]
    fit=h.norm(diff)
    # Last multiply's floor is the outer floor, not part of the error.
    err=fit+remainder+F(1,4)+F(1,8192)
    record.update(residual=ceil(fit*10**6),tail=ceil(remainder*10**6),radius=ceil(err*10**6))
    if err>=H:
        return reject("accuracy")
    return (P,A,B),record|{"kind":"live"}


def design():
    h=helper()
    image=h.prior().image
    records=[]
    bank=[]
    for g in range(5):
        for i in range(128):
            r,d=cell(g,i,h,image)
            records.append(d)
            bank.append(r)
    summary=[]
    for g in range(5):
        group=records[128*g:128*(g+1)]
        summary.append({"tally":dict(Counter(r["kind"] for r in group)),
                        "peak":max(r["radius"] for r in group if r["kind"]=="live")})
    raw=b"".join(struct.pack("<Iii",*r) for r in bank)
    text=("static const struct tuple bank[640]={\n"+"".join("  {%du,%d,%d},\n"%r for r in bank)+"};\n").encode()
    return raw,text,{"plan":sha("PLAN.md"),"script":sha("synth.py"),"bin":digest(raw),"inc":digest(text),
                     "summary":summary,"rows":records}


if __name__=="__main__":
    b,c,d=design()
    (HERE/"bank.bin").write_bytes(b)
    (HERE/"bank.inc").write_bytes(c)
    save("design.json",d)
    print(d["summary"])
