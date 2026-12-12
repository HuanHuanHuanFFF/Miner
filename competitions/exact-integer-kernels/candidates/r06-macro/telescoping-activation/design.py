"""Single-slope curvature after removing the unit tangent. Rational certificates."""
from collections import Counter
from datetime import datetime
from fractions import Fraction as F
from hashlib import sha256
import json
from math import ceil,factorial
from pathlib import Path
import struct
import sys

HERE=Path(__file__).resolve().parent
LO,M,T,Q,S=0x3c000000,1<<23,32768,32768,1<<31
HI=LO+4*M
B=1<<160
ARCH=("rv32im","thumbv6m")
PINS={"host.py":"33dea0c9ab7503e7144bab03455c9568077b38c2bb26fccc855c311732411763",
      "machine.py":"567a38648313404b198d8f9389c9231d4ee53b9cb89f9d8562c10ffb189d6eb3",
      "bank.py":"48a439123c1481f2770e3901a198925c49de80e279fdad36c2323c3026939f25"}


def sha(p):
    return sha256((HERE/p).read_bytes()).hexdigest()


def save(n,x):
    (HERE/n).write_bytes((json.dumps(x,indent=2)+"\n").encode())


def stamp():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def adapters():
    base=HERE.parent/"raw-stair"
    assert all(sha(base/n)==v for n,v in PINS.items())
    sys.path.insert(0,str(base))
    try:
        import host,machine
    finally:
        sys.path.pop(0)
    return host,machine


def bounds(x):
    # exp(2x) reduced to x/2 <= 1/16; each downward step loses <2 units.
    assert 0<x<=F(1,8) and 2*B<16**33*factorial(33)
    y=v=B
    for j in range(1,33):
        v=(v*x.numerator)//(2*j*x.denominator)
        y+=v
    hi=y+65
    for _ in range(2):
        y,hi=y*y//B,(hi*hi+B-1)//B
    return [F(z-B,z+B) for z in (y,hi)]


def same(seq):
    a,b=seq
    assert a==b
    return a


def row(i):
    w=LO+i*2*T
    e=w//M-127
    doc={"center":f"{w:08x}","e":e}
    def drop(reason):
        return (0,0),doc|{"kind":reason}
    if i%128==0:
        return drop("input_seam")
    unit=F(2)**e
    x=unit*(M+w%M)/M
    h=unit*T/M
    assert bounds(x-h)[0]>unit and bounds(x+h)[1]<2*unit
    ys=bounds(x)
    # True Q15 rank residual D = Q*M*(tanh(x)-x)/unit.
    # D'=-Q*y^2, M*D''/2=-Q*unit*y*(1-y^2) in raw-word steps.
    val=[Q*M*(y-x)/unit for y in ys]
    slope=[-Q*y*y for y in ys]
    bend=[-Q*unit*y*(1-y*y) for y in ys]
    A=same(round(b) for b in bend)
    quad=[(z-A)*T*T/M for z in bend]
    # Independent interval sums, so endpoint order is immaterial.
    full=[fn(val)+fn(quad)/2+Q//2+256+F(1,2) for fn in (min,max)]
    goal=[(s-A)*M+T for s in slope]
    H=same(round((v-g)/Q) for v,g in zip(full,goal))
    U=same(round(v)-Q*H for v in full)
    # |tanh'''| <= 2. First shift loses a centered half tick times t/128.
    err=[max(abs(v-Q*H-U) for v in full),
         T*max(abs(s-A-F(U-T,M)) for s in slope),
         max(map(abs,quad))/2,Q*M*h**3/(3*unit),F(T,256),F(1,2)]
    um=abs(U)+T*abs(A)
    vm=ceil(F(um,65536))*T
    pm=um+ceil(F(vm,128))
    doc.update(A=A,H=H,U=U,bounds=[um,vm,pm],
               err_micro=[ceil(z*10**6) for z in err],total_micro=ceil(sum(err)*10**6))
    if not (-T<=A<T and -T<=H<T and max(um,vm,pm)<S):
        return drop("width")
    if sum(err)>=256:
        return drop("precision")
    return ((H<<16)+(A%65536),U),doc|{"kind":"live"}


def build():
    cells,docs=zip(*(row(i) for i in range(512)))
    b=b"".join(struct.pack("<ii",*r) for r in cells)
    src=("static const struct line bank[512]={\n"+
         "".join("  {%d,%d},\n"%r for r in cells)+"};\n").encode()
    stats={}
    for e in range(-7,-3):
        band=[r for r in docs if r["e"]==e]
        live=[r for r in band if r["kind"]=="live"]
        stats[e]={"counts":dict(Counter(x["kind"] for x in band)),
                  "max_micro":max(x["total_micro"] for x in live),
                  "max_abs":[max(x["bounds"][j] for x in live) for j in range(3)],
                  "ranges":{k:[min(x[k] for x in live),max(x[k] for x in live)] for k in ("A","H","U")}}
    return b,src,docs,stats


if __name__=="__main__":
    start=stamp()
    b,src,rows,stats=build()
    (HERE/"bank.bin").write_bytes(b)
    (HERE/"bank.inc").write_bytes(src)
    save("design.json",{"start":start,"finish":stamp(),"files":{n:sha(n) for n in
         ("design.py","PLAN.md","core.c","bank.bin","bank.inc")},"bytes":len(b),"stats":stats,"rows":rows})
    print(stats)
