"""Transfer centered Chebyshev terms to the long signed phase, then test native arithmetic."""
from fractions import Fraction as F
from datetime import datetime
import gzip
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
from types import ModuleType

HERE=Path(__file__).resolve().parent
P=HERE.parent/"carry-span"
S,N,D=1<<31,65536,1<<22
m=N//2
PINS={"design.py":"d6c356ba2499b63eacb2a2a64a391685d85d733a2cbf824d92401bb6df5fc7ab",
      "measure.py":"1ef281ccf2cc851b315aab2de77f3a5872f5747e36a89e75f9d903ae884ab507"}


def stamp():return datetime.now().astimezone().isoformat(timespec="seconds")
def sha(b):return sha256(b).hexdigest()
def dump(p,v):(HERE/p).write_bytes((json.dumps(v,indent=2)+"\n").encode())


assert all(sha((P/n).read_bytes())==h for n,h in PINS.items())
sys.dont_write_bytecode=True
sys.path.insert(0,str(P))
import design as old
from design import HI,LO,U,K
sys.path.pop(0)


def cell(i):
    z=i*N+m
    def at(j):return old.ordinate(HI-LO-j)
    left,right=at(z-m),at(z+m-1)
    if left[-1]!=right[-1]:return (0,0,0),{"tag":"seam"}
    y,b,e,E=at(z)
    h=m*F(2)**(e-23)
    scale=1<<(28-E)
    T=scale*F(y+b,2*U)
    T0=T+32*((126+E)*(1<<23)-K)
    T1,T2,T3,T4=-T*h,T*h*h/2,-T*h**3/6,T*h**4/24
    r=F((z+D//2)%D-D//2,D)
    k=F(m,D)
    assert -F(1,2)<=r-k<=r+k<=F(1,2)
    c=round(-T3/(k*k*m))
    assert 0<=c<256
    l=-c*m
    L0=(T2+T4-2*r*k*l)/(k*k)
    base=c-c*z
    L=base+256*round((L0-base)/256)
    B=(L+c*z)%(2*S)
    assert B%256==c
    d3=T3-l*k*k
    d2=T2+T4-2*r*k*l-k*k*L
    A0=F(1,2)+(T1+3*d3/4-r*r*l-2*r*k*L)/k
    tail=scale*(F(left[1],U)*h**5/120+4*F(b-y,U))
    choices=[]
    for delta in range(-2,3):
        A=round(A0)+delta
        P0=T0-T4/8-r*(A-F(1,2)+r*L)+17
        P0i=round(P0)
        err=(abs(P0i-P0)+abs(A0-A)*k+abs(d2)+abs(d3)/4+T4/8+
             (abs(r)+k)/2+tail)
        # A is a residue; only the sum A+floor(uL) must be in the signed interval.
        bound=abs(A+r*L)+abs(r*l+k*L)+k*abs(l)+1
        choices.append((err,delta,A,P0i,bound))
    err,delta,A,P0i,bound=min(choices)
    ok=err<1 and abs(L)+abs(l)<S and bound<S
    assert 0<32*((126+E)*(1<<23)-K)+scale*F(right[0],U)
    assert 32*((126+E)*(1<<23)-K)+scale*F(left[1],U)<2*S-18
    return ((B,A%(2*S),P0i%(2*S)) if ok else (0,0,0)),{
        "tag":"ok" if ok else "reject","c":c,"adjust":delta,"A":A,"L":L,
        "V_bound":float(bound),"L_bound":abs(L)+abs(l),"err":float(err)}


def main():
    start=stamp()
    table,proof=zip(*(cell(i) for i in range(512)))
    active=[r for r in proof if r["tag"]=="ok"]
    seams=[i for i,r in enumerate(proof) if r["tag"]=="seam"]
    print("rows",len(active),len(seams),"peak",max(r["err"] for r in active),
          "wrap A",sum(abs(r["A"])>=S for r in active))
    buf=b"".join(struct.pack("<III",*p) for p in table)
    (HERE/"bank.bin").write_bytes(buf)
    hist,_,pins=old.src.host.history()
    words=set(hist["rv32im","exp"])
    for i in range(513):
        w=LO+i*N
        words.update(w+j for j in (-1,0,1,N//4,m-1,m,m+1,3*N//4))
    loader=ModuleType("local_host")
    text=(P/"measure.py").read_text(encoding="utf-8")
    for a,b in (("bank[4096]","bank[512]"),("{%du,%du}","{%du,%du,%du}"),
                ('struct.iter_unpack("<II",buf)','struct.iter_unpack("<III",buf)')):
        assert text.count(a)==1
        text=text.replace(a,b)
    sys.path.insert(0,str(P))
    exec(compile(text,str(P/"measure.py"),"exec"),loader.__dict__)
    sys.path.pop(0)
    loader.HERE=HERE
    with TemporaryDirectory(dir=HERE) as tmp:
        rows,hits,cc=loader.native(Path(tmp),words,buf)
    (HERE/"host.u32le.gz").write_bytes(gzip.compress(
         b"".join(struct.pack("<III",*r) for r in rows),mtime=0))
    dump("host.json",{"start":start,"finish":stamp(),"sources":PINS,"kit":old.src.host.PINS,
        "dev":pins,"cc":cc,"rows":proof,"active":len(active),"seams":seams,
        "hits":hits,"total_hits":sum(hits),"sweep":HI-LO+1,"words":len(rows),
        "fallbacks":sum(a<2 for w,y,a in rows),
        "files":{p:sha((HERE/p).read_bytes()) for p in
         ("PLAN.md","core.c","generated.c","bank.bin","host.u32le.gz","run.py")}})
    print(start,stamp(),len(rows),sum(hits))


if __name__=="__main__":
    main()
