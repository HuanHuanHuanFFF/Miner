"""Reconstruct curvature by positive series; check both exclusions by testing cap+1."""
from fractions import Fraction as F
from math import factorial
import json
from det import ROOT,HERE,N,U,sha,save

Q=1<<120
M=1<<23


def endpoint(g,w):
    step=(w//M)-150
    t=F((M+w%M)*(1+(g==4)),1<<(9-step))
    R=1<<238
    assert 0<t<F(1,16) and 2*R<16**53*factorial(53)
    z=a=R
    for i in range(1,53):
        z=z*t.numerator//(t.denominator*i)
        a+=z
    b=a+105
    for _ in range(9):
        a,b=a*a//R,-(-b*b//R)
    def value(t):
        if not g:
            return F(t,R)
        if g==1:
            return F(R,t)
        if g<=3:
            return F((t,R)[g-2],R+t)
        return F(t-R,t+R)
    l,h=sorted(map(value,(a,b)))
    e=next(j for j in range(-26,25) if F(2)**j<=l<F(2)**(j+1))
    assert h<F(2)**(e+1)
    if g<2:
        v,V,K=l,h,l
    elif g==4:
        v,V,K=1-h*h,1-l*l,2*l*(1-h*h)
    else:
        assert h<F(1,2) or l>F(1,2)
        v,V=l*(1-h),h*(1-l)
        K=v*min(abs(2*l-1),abs(2*h-1))
    unit=F(2)**(28-e+step)
    return e,v*unit,V*unit,K*unit*F(2)**step


def reject(n,k,spread,h,m,E):
    if h>n:
        return
    assert h>m
    D=m*(n-1)//(h-m)
    # With b breaks one *integer* gap <= floor((n-1)/b).
    # Directly check the necessary inequality at that minimal gap.
    count=min(n-1,D)
    lo,hi=0,n
    while lo+1<hi:
        b=(lo+hi)//2
        if ((n-1)//b)*(count*spread+E)+count*E>=U:
            lo=b
        else:
            hi=b
    top=m*(1+lo)
    assert h>2*top and (h-2*top)**2*k>8*E*top


def check(n,v,V,K,h,m,E,integral=False,admit=None):
    if h>n:
        return
    assert h>m
    limit=min(n-1,m*(n-1)//(h-m))
    for q in range(1,min(32,limit)+1):
        if admit and not admit(q):
            continue
        if q*((h+m-1)//m-1)>n-1:
            continue
        b=m*(1+((n-1)*(q*(V-v)+E*Q)+E*q*Q)//(Q*U))
        if integral:
            y=(q*v)//Q
            gap=min(q*v-Q*y,Q*(y+1)-q*V)
            if gap>0 and h>b and (h-b)*gap>b*E*Q:
                continue
        assert h>2*b and (h-2*b)**2*q*K>8*b*E*Q
    if limit>=33:
        # No square roots: test the convex majorant at both ends.
        for q in (33,limit):
            bound=m*(1+F(q*(n-1)*(V-v)+Q*E*(n-1+q),Q*U))
            assert h>2*bound and (h-2*bound)**2*q*K>8*bound*E*Q


def main():
    x=json.loads((HERE/"det.json").read_bytes())
    y=json.loads((HERE/"refine.json").read_bytes())
    assert y["first"]==sha("det.json") and y["driver"]==sha("refine.py")
    assert x["script"]==sha("det.py") and x["plan"]==sha("PLAN.md")
    gfile=ROOT/"dispatch-residual/caps.json"
    assert sha(gfile)==x["pins"]["dispatch-residual/caps.json"]
    geom=json.loads(gfile.read_bytes())
    lookup={}
    for r in geom["rows"]:
        w=int(r["base"],16)
        f=("exp","sigmoid","tanh").index(r["f"])
        lookup[2*f+(w>>31),w%(1<<31)]=r["parts"]
    counts=[0,0,0,0]
    for i,(g,w,cells) in enumerate(y["rows"]):
        assert (g,w)==(i//72,122*M+(i%72)*N)
        parts=lookup[g,w//M*M]
        start=w
        for j,(n,v,V,K) in enumerate(cells):
            old=next(t for t in parts if (int(t["first"],16)%(1<<31))<=start<=int(t["last"],16)%(1<<31))
            assert start+n==min(w+N,1+int(old["last"],16)%(1<<31))
            for k in (start,start+n-1):
                e,s,t,r=endpoint(g,k)
                assert e==old["out_exp"] and v<=s*Q<=t*Q<=V and 0<K<=r*Q
            start+=n
            for key,z in x["cases"].items():
                E,bits=map(int,key.split("/"))
                h=z["rows"][i][j]+1
                reject(n,F(old["k_floor_q128"],1<<123),F(old["spread_upper_q128"],1<<123),h,1<<bits,E)
                counts[0]+=1
                counts[1]+=h<=n
            for key,z in y["cases"].items():
                E,isint,m=map(int,key.split("/"))
                h=z["caps"][i][j]+1
                check(n,v,V,K,h,m,E,isint)
                counts[2]+=1
                counts[3]+=h<=n
        assert start==w+N
    print("cap+1 contradictions:",counts)
    save("audit.json",{"driver":sha("audit.py"),"input":sha("refine.json"),"caps":counts})


if __name__=="__main__":
    main()
