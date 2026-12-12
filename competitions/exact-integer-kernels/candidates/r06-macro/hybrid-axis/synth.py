"""The untruncated raw word is retained only in the leading affine factor."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from importlib import util
import json
from pathlib import Path
import struct

HERE=Path(__file__).resolve().parent
LO,M,T,D,Q,S=0xbd000000,1<<23,32768,1<<24,1<<14,1<<31
ARCH=("rv32im","thumbv6m")


def digest(b):
    return sha256(b).hexdigest()


def sha(p):
    return digest((HERE/p).read_bytes())


def save(n,d):
    (HERE/n).write_bytes((json.dumps(d,indent=2)+"\n").encode())


def module(n):
    p=HERE.parent/n
    pins={"embedded-step/synth.py":"edbd0751e272ee184327936a102cbfe761a97c7b509cd3ddbcdf7188aac8ec39",
          "octave-step/synth.py":"de22da15244d6ec240dca96eaa9f7164286e0845ff03354a67bcfe81ab1735ca",
          "octave-step/check.py":"a0bbc8ce8e44d6d40f68d0d37a8d6b499228cbb6e0be2013c6417bc23d82b517"}
    assert sha(p)==pins[n]
    s=util.spec_from_file_location("helper",p)
    h=util.module_from_spec(s)
    s.loader.exec_module(h)
    return h


def cell(j,es,hull):
    e=j.bit_length()-8
    unit=F(2)**e
    x=F(2*j+1,256)
    assert unit<x<2*unit
    mid=S+(127+e)*M+int(M*(x/unit-1))
    first=mid-int(T/unit)
    r={"i":j,"first":first,"e":e}
    l=es.exp(x+F(1,256))[0]
    h=es.exp(x-F(1,256))[1]
    E=es.exponent(l)
    if E!=es.exponent(h):
        return (0,0,0),r|{"kind":"seam"}
    Y=[v*(1<<(37-E)) for v in es.exp(x)]
    eta=max(0,1-unit)/2
    eta=F(eta)
    slope=[(-v/256-v/(8*256**3))/T for v in Y]
    A=es.same(round(z*unit/(1+eta/D)) for z in slope)
    a=A/unit
    desired=[D*(a-z)+a*eta+32768 for z in slope]
    # f2 * t^2 lies in an interval; shift the intercept to its midpoint.
    residual=[v/(2*256**2)+64*a for v in Y]
    off=(126+E)*M
    target=[v+Q*off+9216-F(1,2)+v2/2+32768*eta/D for v,v2 in zip(Y,residual)]
    H=es.same(round((z-d*(1+eta/D))/Q) for z,d in zip(target,desired))
    U=es.same(round((z-Q*H)/(1+eta/D)) for z in target)
    B=(U-A*mid)%(2*S)
    maximum=abs(U)+abs(a)*T
    prod=((maximum+65535)//65536)*T
    limits=[int(maximum),int(prod),int(maximum+(prod+255)//256)]
    assert limits[0]==maximum
    def error(v):
        return hull([v+Q*(off-H)+9216-F(1,2)-U-(U-32768)*eta/D,
                     -v/256-T*a*(1+eta/D)+F((U-32768)*T,D),
                     v/(2*256**2)+64*a,-v/(6*256**3)])
    costs=[max(map(error,Y)),h*(1<<(37-E))/(24*256**4),
           F(1,2),F(64),(maximum+32768)*eta/D]
    why="width" if max(limits)>=S else "precision" if sum(costs)>=1024 else "live"
    r.update(kind=why,U=U,A=A,limits=limits,delta_micro=int(costs[-1]*10**6)+1,
             bound_micro=int(sum(costs)*10**6)+1)
    return ((A%(2*S),B,H) if why=="live" else (0,0,0)),r


def build():
    es=module("embedded-step/synth.py")
    hull=module("octave-step/synth.py").polynomial
    cells,proof=zip(*(cell(j,es,hull) for j in range(4,512)))
    rows=((0,0,0),)*4+cells
    b=b"".join(struct.pack("<III",*t) for t in rows)
    c=("static const struct cell bank[512] = {\n"+"".join("  {%du,%du,%du},\n"%v for v in rows)+"};\n").encode()
    return b,c,{"driver":sha("synth.py"),"plan":sha("PLAN.md"),"bin":digest(b),"inc":digest(c),
                "charts":[dict(Counter(v["kind"] for v in proof if v["e"]==i)) for i in range(-5,2)],
                "peak":max(r["bound_micro"] for r in proof if r["kind"]=="live"),"rows":list(proof)}


if __name__=="__main__":
    b,c,d=build()
    (HERE/"bank.bin").write_bytes(b)
    (HERE/"bank.inc").write_bytes(c)
    save("design.json",d)
    print(d["charts"],d["peak"])
