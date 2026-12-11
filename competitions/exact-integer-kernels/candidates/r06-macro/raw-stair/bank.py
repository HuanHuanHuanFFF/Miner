"""Integrated shared slopes: derive Q8 rows and certify entire real row via interpolation."""
from datetime import datetime
from fractions import Fraction as F
from hashlib import sha256
from math import factorial
from pathlib import Path
import json
import struct

HERE=Path(__file__).resolve().parent
FN=("exp","sigmoid","tanh")
Q=1<<160
S=1<<31
M=1<<23
N=1<<16
START=0x3f800000
K=(0x40000000,0x3e000000,0x3f000000,0x3dc00000,0x3f000000)
STEPS=32


def stamp():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def sha(b):
    return sha256(b).hexdigest()


def dump(n,obj):
    (HERE/n).write_bytes((json.dumps(obj,indent=2)+"\n").encode())


def curve(g,i):
    # Positive fixed exponential at 1+i/(128*STEPS). Taylor on half, then square.
    d=128*STEPS
    a=t=Q
    assert 2*Q<factorial(51)
    for k in range(1,51):
        t=t*(d+i)//(2*d*k)
        a+=t
    b=a+101
    a,b=a*a//Q,-(-b*b//Q)
    def f(y):
        if g==0: return y
        if g==1: return 1/y
        if g==2: return y/(1+y)
        if g==3: return 1/(1+y)
        return (y*y-1)/(y*y+1)
    p,q=sorted((f(F(a,Q)),f(F(b,Q))))
    e=0
    while p<F(2)**e: e-=1
    while p>=F(2)**(e+1): e+=1
    assert q<F(2)**(e+1)
    return p,q,e


def derivatives(g,y):
    if g<2:
        a=y if g==0 else -y
        return a,y,a
    if g<4:
        d=y*(1-y)
        a=d if g==2 else -d
        return a,d*(1-2*y),a*(1-6*d)
    d=1-y*y
    return d,-2*y*d,2*d*(3*y*y-1)


def slope(g,p):
    l,r,e=p
    y=(l+r)/2
    a,_,b=derivatives(g,y)
    return round((a/F(128)-3*b/F(32*128**3))*(1<<(31-e)))


def target(g,p):
    l,r,e=p
    offset=256*((126+e)*M-K[g])
    return offset+(1<<(31-e))*l,offset+(1<<(31-e))*r


def derive(g):
    knots=[curve(g,j*STEPS) for j in range(129)]
    slopes=[slope(g,k) for k in knots]
    rows=[]
    records=[]
    peak=0
    for i in range(128):
        a=slopes[i]
        d=slopes[i+1]-a
        assert max(abs(a),abs(d),abs(slopes[i+1]))<S
        p=knots[i]
        q=knots[i+1]
        status="seam"
        b=0
        cap=None
        if p[2]==q[2]:
            y0,y1=target(g,curve(g,i*STEPS+STEPS//2))
            # +128 rounding +16 guard +1 to center the two nested truncations.
            b=round((y0+y1)/2-F(a,2)-F(d,8))+145
            worst=F()
            for j in range(STEPS+1):
                l,r=target(g,curve(g,i*STEPS+j))
                u=F(j,STEPS)
                est=b-145+u*(a+u*d/2)
                worst=max(worst,abs(est-l),abs(est-r))
            # Derivative of f'' as function of y has absolute value <=4.
            left,right=min(p[0],q[0]),max(p[1],q[1])
            mid=(left+right)/2
            scale=1<<(31-p[2]-14)
            err2=abs(scale*derivatives(g,mid)[1]-d)+2*(right-left)*scale
            limit=1+worst+err2/(8*STEPS**2)
            cap=float(limit)
            safe=limit<16 and 0<b<2*S and 0<min(target(g,p)[0],target(g,q)[0]) and (
               max(target(g,p)[1],target(g,q)[1])+161 < 2*S)
            status="active" if safe else "precision"
            if not safe: b=0
            else: peak=max(peak,cap)
        rows.append((a,b))
        records.append({"j":i,"state":status,"bound":cap})
    rows.append((slopes[-1],0))
    return rows,records,peak


def main():
    start=stamp()
    buf=bytearray()
    audit=[]
    for g in range(5):
        data,rs,peak=derive(g)
        for a,b in data:
            buf.extend(struct.pack("<iI",a,b))
        states={s:sum(r["state"]==s for r in rs) for s in ("active","seam","precision")}
        print(g,states,peak)
        audit.append({"chart":g,"max_error_active":peak,"rows":rs,"states":states})
    (HERE/"bank.bin").write_bytes(buf)
    dump("bank.json",{"start":start,"finish":stamp(),"table_size":len(buf),"sha256":sha(buf),
         "script":sha(Path(__file__).read_bytes()),"plan":sha((HERE/"PLAN.md").read_bytes()),
         "charts":audit})


if __name__=="__main__":
    main()
