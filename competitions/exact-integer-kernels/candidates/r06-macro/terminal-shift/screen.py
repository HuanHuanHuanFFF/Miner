"""Dyadic determinant test for a ring polynomial plus one truncated ring polynomial."""
from collections import Counter
from decimal import Decimal,localcontext
from fractions import Fraction as F
from hashlib import sha256
from importlib import util
from itertools import combinations
import gzip
import json
from math import gcd
from pathlib import Path
from time import monotonic

HERE=Path(__file__).resolve().parent
M,S,U,L,N=1<<23,1<<31,1<<32,1<<16,1<<20
K=1<<12
CHUNKS=4
STEP=L//CHUNKS
FN=("exp","sigmoid","tanh")
ARCH=("rv32im","thumbv6m")


def digest(b):
    return sha256(b).hexdigest()


def sha(n):
    return digest((HERE/n).read_bytes())


def save(n,x):
    (HERE/n).write_bytes((json.dumps(x,indent=2)+"\n").encode())


def helper():
    p=HERE.parent/"payload-base/synth.py"
    assert sha(p)=="24f59e1fd35aa11e711ad0276d369a7016e02eab4bb66a7c60ad1bdfa6e23d0c"
    s=util.spec_from_file_location("history",p)
    h=util.module_from_spec(s)
    s.loader.exec_module(h)
    return h


def project(g,w):
    e=(w>>23)-127
    x=F(M+w%M,1<<(23-e))
    if g==4:
        x*=2
    with localcontext() as ctx:
        ctx.prec=66
        v=Decimal(x.numerator)/Decimal(x.denominator)
        assert F(v)==x
        z=v.exp()
        def f(y):
            if g==0: return y
            if g==1: return 1/y
            if g==2: return y/(1+y)
            if g==3: return 1/(1+y)
            return (y-1)/(y+1)
        lo,hi=sorted(f(F(t)) for t in (z.next_minus(),z.next_plus()))
    def power(t):
        n=t.numerator.bit_length()-t.denominator.bit_length()
        return n-int(t<F(2)**n)
    E=power(lo)
    assert power(hi)==E
    vals=[K*32*((126+E)*M+t*F(2)**(23-E)) for t in (lo,hi)]
    left=vals[0]//1
    assert left==vals[1]//1
    return E,left


def nodes(g,w):
    e=w//M-127
    ps=[]
    for i in range(16):
        base=w+i*L
        row=[]
        for j in range(CHUNKS):
            x=base+j*STEP
            a,b=project(g,x),project(g,x+STEP-1)
            err=None
            if a[0]==b[0]:
                # |f''|/2^E <= 2 (exp and sigmoid) or 4 (tanh).
                # The linear interpolation error is max|F''|*dx^2/8.
                z=32*K*M*(4 if g==4 else 2)*F(2)**(2*(e-23))*(STEP-1)**2/8
                err=1-(-z//1)
            row.append([a[1],b[1],err])
        ps.append(row)
    return ps


def triples():
    for i,j,k in combinations(range(16),3):
        a,b=j-i,k-j
        g=gcd(a,b)
        a,b=a//g,b//g
        yield i,j,k,b,a,a+b


TRIPLES=list(triples())


def dist(lo,hi,period):
    # Distance of the closed interval from the lattice.
    return 0 if -(-lo//period)<=hi//period else min(lo%period,(-hi)%period)


def masks(window):
    edges=[0,0]
    for i,(x,y,z,b,a,n) in enumerate(TRIPLES):
        l,j,r=window[x],window[y],window[z]
        if l[2] is None or j[2] is None or r[2] is None:
            continue
        c=b*l[0]+a*r[0]-n*j[0]
        d=b*l[1]+a*r[1]-n*j[1]
        error=b*l[2]+a*r[2]+n*j[2]
        low,high=min(c,d)-error,max(c,d)+error
        span=dist(low,high,U*K)
        for index,w in enumerate((61,2)):
            # Q5 lift of correct accepted p differs from the true Q5 rank,
            # up to a common translation, by a range of width 61 or 2.
            need=max(2,-(-span//(K*n))-(w-1))
            q=1<<(need-1).bit_length()
            if q>U or dist(low,high,q*K)>(w+1)*n*K:
                edges[index]|=1<<i
    assert edges[0]&~edges[1]==0
    return edges


def largest(edges):
    bans=[[0]*16 for _ in range(16)]
    while edges:
        bit=edges&-edges
        i,j,k,*_=TRIPLES[bit.bit_length()-1]
        bans[i][j]|=1<<k
        edges^=bit
    best=0
    def visit(chosen,left):
        nonlocal best
        if chosen.bit_count()>best.bit_count():
            best=chosen
        while left and chosen.bit_count()+left.bit_count()>best.bit_count():
            bit=left&-left
            j=bit.bit_length()-1
            left^=bit
            allowed=left
            seen=chosen
            while seen:
                t=seen&-seen
                allowed&=~bans[t.bit_length()-1][j]
                seen^=t
            visit(chosen|bit,allowed)
    visit(0,65535)
    return best


def run():
    tic=monotonic()
    cases=[]
    caps=[]
    total=[0,0]
    counts=[Counter(),Counter()]
    examples=[]
    for g in range(5):
        for j in range(72):
            w=(122*M)+j*N
            ps=nodes(g,w)
            loss=[0,0]
            groups=[]
            for i,window in enumerate(zip(*ps)):
                q=masks(window)
                m=list(map(largest,q))
                for k in (0,1):
                    loss[k]+=(16-m[k].bit_count())*STEP
                    counts[k][m[k].bit_count()]+=1
                    total[k]+=(16-m[k].bit_count())*STEP*(1+(g==4))
                groups.append({"masks":list(map(hex,q)),"allowed":m})
                if q[0] and not any(v[0]==g for v in examples):
                    t=TRIPLES[(q[0]&-q[0]).bit_length()-1]
                    examples.append([g,w,i,t])
            cases.append([g,w,ps,groups])
            caps.append([g,w,*loss])
    raw="".join(json.dumps(r,separators=(",",":"))+"\n" for r in cases).encode()
    (HERE/"determinants.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    return {"driver":sha("screen.py"),"plan":sha("PLAN.md"),"K":K,"stride":STEP,
            "proofs":sha("determinants.jsonl.gz"),"plain":digest(raw),"rows":len(cases),
            "order":"arbitrary correct hit; strict Q5 absolute error under 1",
            "histograms":counts,"minimum_misses":total,"examples":examples,"caps":caps,
            "seconds":round(monotonic()-tic,3)}


if __name__=="__main__":
    d=run()
    save("screen.json",d)
    print(d["minimum_misses"],d["histograms"],d["seconds"])
