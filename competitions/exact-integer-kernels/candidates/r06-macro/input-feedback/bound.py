"""Envelope for an affine carrier plus any raw-input feedback in a circular arc."""
from datetime import datetime
from fractions import Fraction as F
from hashlib import sha256
from importlib import util
from math import factorial,isqrt
from pathlib import Path
import json

HERE=Path(__file__).resolve().parent
P=HERE.parent
N,M,U,B=1<<20,1<<23,1<<32,1<<192
PIN="b6e4254918fa9e4959deb7ebf905047cabd87f86961a2e3d522c9a398e7c3ec4"
SHIFTS=(10,11,12,13,14,15,16,17,18,19,20,24,31)


def stamp():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def sha(n):
    return sha256((HERE/n).read_bytes()).hexdigest()


def binding():
    path=P/"feedback-shape/bound.py"
    assert sha(path)==PIN
    spec=util.spec_from_file_location("prior",path)
    old=util.module_from_spec(spec)
    spec.loader.exec_module(old)
    old.load("terminal-shift/screen.py")
    price=old.load("terminal-shift/price.py")
    return old,price


def endpoint(g,w):
    # exp(z/256) < exp(1/8); the uncomputed tail costs <1 Q192 unit.
    assert 2*B<8**41*factorial(41)
    z=(M+w%M)<<(192+w//M%256-150-8+(g==4))
    assert 0<z<=B//8
    lo=v=B
    for k in range(1,41):
        v=v*z//(B*k)
        lo+=v
    hi=lo+81
    for _ in range(8):
        lo,hi=lo*lo//B,(hi*hi+B-1)//B
    for x in (lo,hi):
        yield (F(x,B),F(B,x),F(x,x+B),F(B,x+B),F(x-B,x+B))[g]


def geometry(g,w,z,b):
    ys=[*endpoint(g,w),*endpoint(g,z)]
    assert F(2)**b<min(ys)<=max(ys)<F(2)**(b+1)
    if g in (2,3):
        assert max(ys)<F(1,2) or min(ys)>F(1,2)
    e=w//M%256-127
    def factors(y):
        return [(y,y),(y*(1-y),y*(1-y)*abs(1-2*y)),(1-y*y,2*y*(1-y*y))][g//2]
    v,k=zip(*(factors(y) for y in ys))
    rate=32*F(2)**(e-b)*B
    curve=rate*F(2)**(e-23)
    return [z-w+1,int(min(v)*rate),int(max(v)*rate)+1,int(min(k)*curve)]


def pieces(data):
    rows=[]
    for r in data["rows"]:
        start=int(r["base"],16)
        g=2*("exp","sigmoid","tanh").index(r["f"])+(start>>31)
        if g==5:
            continue
        for w in range(start,start+8*N,N):
            parts=[]
            for p in r["parts"]:
                l=max(w,int(p["first"],16))
                h=min(w+N-1,int(p["last"],16))
                if l<=h:
                    geo=geometry(g,l,h,p["out_exp"])
                    assert geo[-1]>=32*p["k_floor_q128"]*(1<<64)>0
                    parts.append([l,h,p["out_exp"],*geo])
            assert sum(x[3] for x in parts)==N
            rows.append([g,w%(1<<31),parts])
    assert len(rows)==360
    return rows


def cap(n,v,V,K,width):
    # For h hits sorted by input, among pairs separated by m *ranks*
    # one has raw gap d between m and floor(m(n-1)/(h-m)).
    W=width+61
    den=(U-W)*B-(n-1)*(V-v)
    assert den>0 and (n-1)*V+W*B<U*B//2
    m=(n-1)*W*B//den+1
    # A chain holding j hits needs floor((j-1)^2/4) d^2 K <= 2W B.
    # Thus h <= d+sqrt(d^2+8WB/K), increasing in d.
    def possible(h):
        if h<=m:
            return True
        d=min(n-1,m*(n-1)//(h-m))
        return h<=d+isqrt(d*d+8*W*B//K)
    lo,hi=0,n+1
    while hi-lo>1:
        h=(lo+hi)//2
        if possible(h):
            lo=h
        else:
            hi=h
    return lo


def main():
    start=stamp()
    old,price=binding()
    geom=pieces(old.load("dispatch-residual/caps.json"))
    tests={}
    for s in SHIFTS:
        hits=[[cap(*p[3:],(U>>s)-1) for p in seq] for _,_,seq in geom]
        caps=[(g,w,N-sum(v)) for (g,w,_),v in zip(geom,hits)]
        stats=old.charge(price,caps)
        tests[s]=stats|{"caps":hits}
        print(s,stats["miss"],[round(x,6) for x in stats["ratio"]["8K"]],flush=True)
    out={"start":start,"finish":stamp(),"script":sha("bound.py"),"plan":sha("PLAN.md"),
         "helper":PIN,"pins":old.PINS,"geometry":geom,"tests":tests}
    (HERE/"bound.json").write_bytes((json.dumps(out,separators=(",",":"))+"\n").encode())


if __name__=="__main__":
    main()
