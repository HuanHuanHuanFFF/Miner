"""One 25-bit phase, three negative projections. Integer Taylor interval synthesis."""
from fractions import Fraction as F
from datetime import datetime
import gzip
from hashlib import sha256
import json
from math import factorial
from pathlib import Path
import struct
import sys

HERE=Path(__file__).resolve().parent
P=HERE.parent/"raw-stair"
PINS={"host.py":"33dea0c9ab7503e7144bab03455c9568077b38c2bb26fccc855c311732411763",
      "machine.py":"567a38648313404b198d8f9389c9231d4ee53b9cb89f9d8562c10ffb189d6eb3",
      "bank.py":"48a439123c1481f2770e3901a198925c49de80e279fdad36c2323c3026939f25"}
FN=("exp","sigmoid","tanh")
M=1<<23
N=65536
D=4*M
S=1<<31
U=1<<160
LO=(0xbd000000,0xbd800000,0xbc800000)
K=(0x3f000000,0x3e800000,0)
assert [hex(w+D-1) for w in LO]==["0xbeffffff","0xbf7fffff","0xbe7fffff"]


def stamp():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def sha(b):
    return sha256(b).hexdigest()


def dump(n,obj):
    (HERE/n).write_bytes((json.dumps(obj,indent=2)+"\n").encode())


assert all(sha((P/n).read_bytes())==h for n,h in PINS.items())
sys.dont_write_bytecode=True
sys.path.insert(0,str(P))
import host,machine
sys.path.pop(0)


def word(f,z):
    return LO[f]+(z if f==2 else D-1-z)


def ordinate(f,w):
    e=w//M-383
    x=F(M+w%M)*(F(2)**(e-23))
    # All arguments in (0,1). Directed Q160 positive series with <2 ticks
    # recurrence loss per term and <1 tick tail from term 51.
    assert 0<x<1 and 2*U<factorial(51)
    t=a=U
    for i in range(1,51):
        t=t*x.numerator//(x.denominator*i)
        a+=t
    def mapy(v):
        u=F(v,U)
        if f==0:return 1/u
        if f==1:return 1/(1+u)
        return (u*u-1)/(u*u+1)
    y,b=sorted((mapy(a),mapy(a+101)))
    return x,y,b,e


def coefficients(f,j):
    w0=word(f,j*N)
    w1=word(f,j*N+N-1)
    z=j*N+N//2
    x,yl,yh,e=ordinate(f,word(f,z))
    x0,l0,h0,e0=ordinate(f,w0)
    x1,l1,h1,e1=ordinate(f,w1)
    assert e0==e==e1
    E=(-1,-2,e)[f]
    if min(l0,l1)<F(2)**E:
        assert f==2 and max(h0,h1)>=F(2)**E
        return (0,0),{"status":"seam"}
    assert max(h0,h1)<F(2)**(E+1)
    y=(yl+yh)/2
    scale=1<<(31-E)
    dx=F(2)**(e-23)
    value=x-y if f==2 else y
    d1=(y,y*(1-y),y*y)[f]
    d2=(y,y*(1-y)*(1-2*y),2*y*(1-y*y))[f]
    a0=scale*d2*dx**2*D/2
    a=round(a0)
    assert 0<=a<64
    want=scale*d1*dx*D-a*z
    center=a*z+a
    L=center+64*round((want-center)/64)
    b=(L-a*z)%(2*S)
    assert b%64==a
    low,high=(-S,S) if f==2 else (0,2*S)
    if not low<=L-a*(N//2)<=L+a*(N//2)<high:
        return (0,0),{"status":"range","L":L}
    # Q8 ordinate: exp and sigmoid subtract the exponent prefix; tanh
    # uses the signed raw word as the carrier and puts only the deficit in p.
    offset=0 if f==2 else -S
    T=scale*value+offset
    bending=(a0-a)*(N//2)**2/D
    d=round(T-F(z*L,D)+bending/2+F(289,2))%(2*S)
    for xe,l,h in ((x0,l0,h0),(x1,l1,h1)):
        lo,hi=(xe-h,xe-l) if f==2 else (l,h)
        assert 0<scale*lo+offset<=scale*hi+offset<2*S-161
    third=(max(h0,h1),F(1,4),F(2))[f]
    span=dx*(N//2)
    error=(1+abs(bending)/2+abs(want-L)*F(N//2,D)+scale*third*span**3/6+
           scale*(yh-yl)*(1+2*span+2*span**2))
    if error>=16:
        return (0,0),{"status":"loss","error":float(error)}
    return (b,d),{"status":"ok","error":float(error),"L":L,"a":a}


def main():
    start=stamp()
    table=bytearray()
    report=[]
    cells=[]
    for f,fn in enumerate(FN):
        for k in range(4):
            cases=[]
            for j in range(128*k,128*(k+1)):
                entry,r=coefficients(f,j)
                cases.append(r)
                table.extend(struct.pack("<II",*entry))
            cells.extend(cases)
            ok=[r for r in cases if r["status"]=="ok"]
            stats={"fn":fn,"e":word(f,128*N*k)//M-383,
                   "peak":max(r["error"] for r in ok),
                   "min_a":min(r["a"] for r in ok),"max_a":max(r["a"] for r in ok),
                   "min_L":min(r["L"] for r in ok),"max_L":max(r["L"] for r in ok),
                   **{s:sum(r["status"]==s for r in cases) for s in ("ok","range","seam","loss")}}
            print(stats)
            report.append(stats)
    (HERE/"bank.bin").write_bytes(table)
    rows=gzip.compress(b"".join((json.dumps(r)+"\n").encode() for r in cells),mtime=0)
    (HERE/"rows.jsonl.gz").write_bytes(rows)
    dump("design.json",{"start":start,"finish":stamp(),"script":sha(Path(__file__).read_bytes()),
          "plan":sha((HERE/"PLAN.md").read_bytes()),"table":sha(table),"rows":sha(rows),
          "bytes":len(table),"stats":report})


if __name__=="__main__":
    main()
