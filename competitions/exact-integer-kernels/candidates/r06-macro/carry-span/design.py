"""Global Q5 rank, per-binade phase, signed gain."""
from datetime import datetime
from fractions import Fraction as F
from hashlib import sha256
import gzip
import json
from math import factorial
from pathlib import Path
import struct
import sys

HERE=Path(__file__).resolve().parent
M,S,N=1<<23,1<<31,8192
K=0x39800000
HI=0xc0ffffff
LO=0xbf000000
U=1<<160


def sha(b):
    return sha256(b).hexdigest()


def stamp():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def dump(path,d):
    (HERE/path).write_bytes((json.dumps(d,indent=2)+"\n").encode())


SRC=HERE.parent/"phase-span/build.py"
assert sha(SRC.read_bytes())=="03c4dc378994af47307332675d8c8e261669e1d462f840e115b78170b0e0f599"
sys.dont_write_bytecode=True
sys.path.insert(0,str(SRC.parent))
import build as src
sys.path.pop(0)


def ordinate(z):
    w=HI-z
    e=w//M-383
    d=1<<(23-e)
    n=M+w%M
    t=y=U
    assert n<8*d and 2*U<factorial(51)
    for i in range(1,51):
        t=t*n//(8*d*i)
        y+=t
    h=y+101
    for _ in range(3):
        y,h=y*y//U,-(-h*h//U)
    lo,hi=U*U//h,-(-U*U//y)
    E=lo.bit_length()-161
    assert E==hi.bit_length()-161
    return lo,hi,e,E


def cell(i):
    m=N//2
    z=i*N+m
    u=z%M
    l,r=ordinate(z-m),ordinate(z+m-1)
    if l[-1]!=r[-1]:
        return (0,0),{"status":"seam","row":i}
    a,b,e,E=ordinate(z)
    assert e==l[2]==r[2] and E==l[-1]
    y=F(a+b,2*U)
    dx=F(2)**(e-23)
    f=1<<(28-E)
    h=m*dx
    T=f*y+32*((126+E)*M-K)
    T1,T2,T3=f*y*h,f*y*h*h/2,f*y*h**3/6
    gain=round(T2*M/m**2)
    assert 0<=gain<1024
    target=(T1+3*T3/4)*M/m-gain*u
    # L is constrained by low 10 bits of b supplying the free curvature.
    base=gain*(z+1)
    L=base+1024*round((target-base)/1024)
    B=(L-gain*z)%(2*S)
    assert B%1024==gain
    residual=T2-F(gain*m*m,M)
    ideal=T-F(u*L,M)+residual/2+18
    d=round(ideal)
    # Test the real numerator BEFORE the last floor, whose interval is half-open.
    error=(abs(ideal-d)+abs(residual)/2+abs(T3)/4+abs(L-target)*F(m,M)+
           f*F(r[1],U)*h**4/24+f*F(b-a,U)*4)
    assert 0<32*((126+E)*M-K)+f*F(l[0],U)
    assert 32*((126+E)*M-K)+f*F(r[1],U)<2*S-20
    ok=(-S<=L-gain*m and L+gain*m<S and error<2)
    values={"row":i,"status":"active" if ok else "limit","E":E,"a":gain,"L":L,"bound":float(error)}
    return ((B,d%(2*S)) if ok else (0,0)),values


def main():
    start=stamp()
    rows,cells=[],[]
    for i in range(4096):
        p,r=cell(i)
        rows.append(r)
        cells.append(p)
    buf=b"".join(struct.pack("<II",*p) for p in cells)
    flow=gzip.compress(b"".join((json.dumps(r)+"\n").encode() for r in rows),mtime=0)
    (HERE/"bank.bin").write_bytes(buf)
    (HERE/"rows.jsonl.gz").write_bytes(flow)
    good=[r for r in rows if r["status"]=="active"]
    record={"start":start,"finish":stamp(),"driver":sha(Path(__file__).read_bytes()),
        "plan":sha((HERE/"PLAN.md").read_bytes()),"table":sha(buf),"records":sha(flow),
        "bytes":len(buf),"active":len(good),"peak":max(r["bound"] for r in good),
        "min_L":min(r["L"] for r in good),"max_L":max(r["L"] for r in good),
        "negative_gains":sum(r["L"]<0 for r in good),
        "seams":[r["row"] for r in rows if r["status"]=="seam"],
        "limited":sum(r["status"]=="limit" for r in rows)}
    print(record)
    dump("design.json",record)


if __name__=="__main__":
    main()
