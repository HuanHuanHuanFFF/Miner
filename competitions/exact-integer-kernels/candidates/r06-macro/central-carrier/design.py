"""Co-design Q9 output mantissa and the moving signed first-derivative field."""
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from datetime import datetime
from math import ceil,factorial
from pathlib import Path
import json
import struct
import sys

HERE=Path(__file__).resolve().parent
LO,M,T,Q,S=0x3f800000,1<<23,8192,512,1<<31
HI=LO+2*M
B=1<<160
ARCH=("rv32im","thumbv6m")
PINS={"host.py":"33dea0c9ab7503e7144bab03455c9568077b38c2bb26fccc855c311732411763",
      "machine.py":"567a38648313404b198d8f9389c9231d4ee53b9cb89f9d8562c10ffb189d6eb3",
      "bank.py":"48a439123c1481f2770e3901a198925c49de80e279fdad36c2323c3026939f25"}


def sha(n):
    return sha256((HERE/n).read_bytes()).hexdigest()


def save(n,x):
    (HERE/n).write_bytes((json.dumps(x,indent=2)+"\n").encode())


def stamp():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def adapters():
    p=HERE.parent/"raw-stair"
    assert all(sha(p/n)==v for n,v in PINS.items())
    sys.path.insert(0,str(p))
    try:
        import host,machine
    finally:
        sys.path.pop(0)
    return host,machine


@lru_cache(None)
def box(n):
    # tanh(n/M), exp(2n/M) reduced by 64; positive 32 terms.
    assert 0<n<=4*M and 2*B<8**33*factorial(33)
    lo=t=B
    for k in range(1,33):
        t=(t*n)//(k<<28)
        lo+=t
    hi=lo+65
    for _ in range(6):
        lo,hi=lo*lo//B,(hi*hi+B-1)//B
    return F(lo-B,lo+B),F(hi-B,hi+B)


def cell(i):
    w=LO+2*T*i
    e=w//M-127
    g=1<<e
    doc={"center":f"{w:08x}","e":e}
    def fail(s):
        return (0,0),doc|{"kind":s}
    if not i%512:
        return fail("input_seam")
    n=g*(M+w%M)
    yl=box(n-g*T)[0]
    yh=box(n+g*T)[1]
    assert F(1,2)<yl<yh<1
    y=sum(box(n))/2
    val=Q*M*(2*y-1)
    slope=2*g*Q*(1-y*y)
    curv=g*y*slope
    cubic=F(2*Q*g**3*T**3,3*M*M)*(1-y*y)*(3*y*y-1)
    A=round(curv)
    assert 0<=A<Q
    # u - (floor(u/8192)*t >> 10) has slope A-(U-4096)/M.
    # Co-fit U and encoded C, matching the intercept to a full tick.
    goal=(A-slope-F(3,4)*cubic/T)*M+4096
    target=val+(A-curv)*T*T/(2*M)+F(527,2)
    C=Q*round((target-goal)/Q)
    U=round(target)-C
    um=abs(U)+A*T
    prod=ceil(F(um,8192))*T
    last=um+ceil(F(prod,1024))
    doc.update(A=A,U=U,C=C,abs_bounds=[um,prod,last])
    if not (0<=C<2*S and max(um,prod,last)<S):
        return fail("width")
    # Prove from actual encoded integers at 9 nodes, plus residual curvature.
    err=F()
    for t in range(-T,T+1,2048):
        u=U+A*t
        p=C+u-F((u-4096)*t,M)-F(527,2)
        err=max(err,*[abs(p-Q*M*(2*z-1)) for z in box(n+g*t)])
    # y*(1-y^2) decreases throughout [tanh(1),tanh(4)].
    k=max(abs(A-2*Q*g*g*z*(1-z*z)) for z in (yl,yh))
    rem=k*2*2048**2/(8*M)
    total=err+rem+F(9,2)
    doc.update(knot_micro=ceil(err*10**6),rem_micro=ceil(rem*10**6),total_micro=ceil(total*10**6))
    assert Q*M*(2*yl-1)>0 and Q*M*(2*yh-1)+272<2*S
    if total>=8:
        return fail("precision")
    return ((A<<23)+(C>>9),U),doc|{"kind":"live"}


def build():
    cells,rows=zip(*(cell(i) for i in range(1024)))
    raw=b"".join(struct.pack("<Ii",*x) for x in cells)
    inc=("static const struct entry bank[1024]={\n"+
         "".join("  {%du,%d},\n"%x for x in cells)+"};\n").encode()
    stats=[]
    for e in range(2):
        band=[v for v in rows if v["e"]==e]
        live=[v for v in band if v["kind"]=="live"]
        stats.append({"live":len(live),"failures":[[v["center"],v["kind"]] for v in band if v["kind"]!="live"],
                      "max_abs":list(map(max,zip(*(v["abs_bounds"] for v in live)))),
                      "max_micro":max(v["total_micro"] for v in live),
                      "ranges":{k:[min(v[k] for v in live),max(v[k] for v in live)] for k in ("A","U")}})
    return raw,inc,list(rows),stats


if __name__=="__main__":
    start=stamp()
    raw,inc,rows,stats=build()
    (HERE/"bank.bin").write_bytes(raw)
    (HERE/"bank.inc").write_bytes(inc)
    save("design.json",{"start":start,"finish":stamp(),"files":{n:sha(n) for n in
         ("design.py","PLAN.md","core.c","bank.bin","bank.inc")},"bytes":len(raw),"stats":stats,"rows":rows})
    print(stats)
