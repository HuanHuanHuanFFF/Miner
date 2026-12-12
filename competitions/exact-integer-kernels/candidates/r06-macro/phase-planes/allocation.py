"""Integrate the cheapest available rejection mass, respecting the old stratum prices."""
from collections import defaultdict
from math import erfc,exp,ldexp,pi,sqrt
from fractions import Fraction as F
import json
import struct
from planes import ROOT,HERE,sha,save,billing

M,N,S=1<<23,1<<20,1<<31
L=N//8
Q=1<<60


def floor(x):
    return int(x*Q)


def placement(f,w,n,prices):
    # A linear relaxation for Typical: replace declining density by the
    # value at the right edge of each fragment, then fill by unit cost.
    assert len(prices)==8 and 0<=n<=N and min(prices)>0
    if not n:
        return [0]*3
    unit=ldexp(1.,w%S//M-150)
    start=(M+w%M)*unit
    prob=((3,.9 if w>=S else .1),) if f==0 else ((3,.4),(1,.1))
    def rate(x):
        return sqrt(2/pi)*sum(c*exp(-.5*(x/sd)**2)/sd for sd,c in prob)
    end=start+N*unit
    cheap=min(prices)*sum(c*(erfc((end-n*unit)/(sd*sqrt(2)))-erfc(end/(sd*sqrt(2)))) for sd,c in prob)
    fragments=sorted(floor(unit*prices[j//L]*rate(start+(j+1024)*unit)) for j in range(0,N,1024))
    full,tail=divmod(n,1024)
    partial=fragments[full]*tail if tail else 0
    typical=max(floor(cheap),1024*sum(fragments[:full])+partial)
    total=sum(p*max(0,min(n-i*L,L)) for i,p in enumerate(sorted(prices)))
    return [typical,total*Q//(78*M),total*Q//(512*M)]


def cross():
    import sys
    sys.path.insert(0,str(ROOT/"raw-stair"))
    try:
        from host import history
        return history()
    finally:
        sys.path.pop(0)


def main():
    d=json.loads((HERE/"bridge.json").read_bytes())
    assert d["script"]==sha("bridge.py") and d["first"]==sha("planes.json")
    stream=ROOT/"winding-rank"
    head=json.loads((stream/"front.json").read_bytes())
    assert sha(stream/"trace.bin")==head["trace"]
    calls=iter(struct.iter_unpack("<IIIBB",(stream/"trace.bin").read_bytes()))
    old,_,pins=cross()
    lanes=[]
    for f,fn in enumerate(("exp","sigmoid","tanh")):
        for arch in ("rv32im","thumbv6m"):
            key=arch+"-"+fn
            paths=head["targets"][key]["paths"]
            hit,miss=[int(next(iter(paths[x]))) for x in ("hit","miss")]
            base,fee,live,extra=[[0,0,0] for _ in range(4)]
            groups=defaultdict(list)
            lane=old[arch,fn]
            for w in sorted(lane):
                w0,g,y,rate,prior=next(calls)
                ref,mu=lane[w]
                e=w%S//M
                active=(102,103,115)[f]<=e<(134,134,131)[f]
                assert w==w0
                for i,weight in enumerate(mu):
                    base[i]+=(floor(weight)+1)*ref
                    fee[i]+=floor(weight)*(hit if active else rate)
                    live[i]+=floor(weight)*active
                if 122<=e<131:
                    groups[w//N*N].append(ref+miss+1-hit)
            assert len(groups)==144
            for start,prices in groups.items():
                k=min(2*f+start//S,4)*72+(start%S-122*M)//N
                n=d["results"]["61"]["counts"][k][3]
                cost=placement(f,start,n,prices)
                extra=[a+b for a,b in zip(extra,cost)]
            lanes.append([key,base,fee,live,extra])
    assert next(calls,None) is None
    def score(c):
        r=F(73728**2,(65536+18960)*(65536+20500))**30
        for key,base,fee,live,extra in lanes:
            for a,b,n,t,w in zip(base,fee,live,extra,(11,6,1)):
                r*=F(b+c*n+t,a)**w
        return [float(r)**(1/120),r>F(9,10)**120]
    summary={i:score(i) for i in (4,5,6)}
    before=d["results"]["61"]["scores"]["best"]["ratio"]["8K"]
    assert all(v[0]>=before[k]-1e-12 for k,v in summary.items())
    print(summary,before[5])
    save("allocation.json",{"driver":sha("allocation.py"),"bridge":sha("bridge.json"),"trace":head["trace"],
                            "dev":pins,"Q":Q,"lanes":lanes,"scores":summary})


if __name__=="__main__":
    main()
