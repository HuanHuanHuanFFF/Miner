"""Exact exchange solver for uniform rank shelves on arbitrary raw offsets.

The real relaxed shelf is |P(t_i)-rank_i|<=1/2.  Rejects are supported by
p+2 EXACT integer annihilator weights and never depend on phase heuristics,
floating point, equidistance, or the candidate's coefficient encoding.
"""
from bisect import bisect_left
from fractions import Fraction as F
import math


def annihilator(xs):
    d = [math.prod(x-y for j,y in enumerate(xs) if j!=i) for i,x in enumerate(xs)]
    assert all(d)
    scale = math.lcm(*d)
    return tuple(scale//v for v in d)


def evalnum(c,x):
    v=0
    for a in reversed(c):
        v=v*x+a
    return v


def poly(xs,ys):
    """Newton interpolation, then exact integer power-basis numerator."""
    ys=list(map(F,ys))
    for k in range(1,len(ys)):
        for j in range(len(ys)-1,k-1,-1):
            ys[j]=(ys[j]-ys[j-1])/(xs[j]-xs[j-k])
    p=[ys[-1]]
    for k in range(len(xs)-2,-1,-1):
        p=[ys[k]-xs[k]*p[0]]+[p[j-1]-xs[k]*p[j] for j in range(1,len(p))]+[p[-1]]
    q=math.lcm(*(v.denominator for v in p))
    return tuple(int(v*q) for v in p),q


def verify_cut(witness, degree):
    """Replay a strict separation of the closed slabs by integer arithmetic."""
    xs,ys,ws=witness
    assert len(set(xs))==len(ys)==len(ws)==degree+2
    assert all(sum(w*(x**j) for w,x in zip(ws,xs))==0 for j in range(degree+1))
    delta=abs(sum(w*y for w,y in zip(ws,ys)))
    tot=sum(map(abs,ws))
    assert 2*delta>tot
    return delta,tot


def solve(xs, ys, degree, cap=45, optimize=True):
    assert degree in (2,3)
    xs,ys=tuple(map(int,xs)),tuple(map(int,ys))
    assert len(xs)==len(ys) and all(a<b for a,b in zip(xs,xs[1:]))
    k=degree+2
    assert len(xs)>=k
    a=[i*(len(xs)-1)//(k-1) for i in range(k)]
    last=F(-1)
    for rounds in range(1,cap+1):
        u=tuple(xs[j] for j in a)
        y=tuple(ys[j] for j in a)
        w=annihilator(u)
        delta=sum(i*j for i,j in zip(w,y))
        tot=sum(map(abs,w))
        if 2*abs(delta)>tot:
            witness=(u,y,w)
            verify_cut(witness,degree)
            return {"kind":"cut","exact_radius_lb":F(abs(delta),tot),
                    "witness":witness,"exchanges":rounds}
        e=F(abs(delta),tot)
        assert e>last
        last=e
        s=[(1 if wi>0 else -1)*(1 if delta>=0 else -1) for wi in w]
        c,d=poly(u[:-1],[z-e*si for z,si in zip(y[:-1],s)])
        assert (F(y[-1])-F(evalnum(c,u[-1]),d)) == e*s[-1]
        v,j=max(((abs(ys[i]*d-evalnum(c,x)),i) for i,x in enumerate(xs)),
                key=lambda a:a[0])
        err=F(v,d)
        if err<=e or (not optimize and 2*v<=d):
            return {"kind":"feasible","exact_radius":err,"coeff":c,"denom":d,
                    "max_off":xs[j],"exchanges":rounds}
        si=1 if ys[j]*d>evalnum(c,xs[j]) else -1
        t=bisect_left(a,j)
        assert t==k or a[t]!=j
        if t==0:
            a=([j]+a[1:]) if si==s[0] else ([j]+a[:-1])
        elif t==k:
            a=(a[:-1]+[j]) if si==s[-1] else (a[1:]+[j])
        elif s[t-1]==si:
            a[t-1]=j
        else:
            assert s[t]==si
            a[t]=j
    # Never turn the finite resource limit into a mathematical conclusion.
    return {"kind":"unknown","exchanges":cap}
