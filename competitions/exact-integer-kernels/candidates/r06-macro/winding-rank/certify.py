"""Independent certificate check at the crossing: integer inequalities and a 120th power."""
from collections import defaultdict
from fractions import Fraction as F
from math import erfc,ldexp,sqrt,gcd
from pathlib import Path
import json
import struct
from det import N,U,HERE,ROOT,api,save,sha

Q=1<<120
M=1<<23
S=1<<31


def test(c,h,m):
    n,l,r,k=c
    assert 0<h<=n+1
    if h>n:
        return 0
    assert h>m
    end=min(n-1,m*(n-1)//(h-m))
    for q in range(4,min(end,32)+1):
        b=m*(1+((q*(r-l)+61*Q)*(n-1)+q*61*Q)//(Q*U))
        if h>m*(1+(n-1)//q):
            continue
        # Congruence classes of q times the corrected slope, not
        # classes of H. Test both adjacent translates of each class.
        for x in range(32):
            span=max(a-z for a in range(2,32) for z in range(2,a+1)
                     if (a-z)%gcd(x,32)==0)
            E=32+span
            if h>2*b and k*q*(h-2*b)**2>8*E*Q*b:
                continue
            y=Q*(x+32*((q*l//Q-x)//32))
            assert h>b and min(q*l-y,y+32*Q-q*r)*(h-b)>b*E*Q
    if end>=33:
        for q in (33,end):
            b=m*(1+F((n-1)*(q*(r-l)+61*Q)+q*61*Q,Q*U))
            assert h>2*b and k*q*(h-2*b)**2>8*61*Q*b
    return 1


def main():
    x=json.loads((HERE/"congruence.json").read_bytes())
    cells=json.loads((HERE/"refine.json").read_bytes())["rows"]
    case=x["tests"]["8192"]
    counts=0
    losses={}
    for (g,w,parts),hits in zip(cells,case["caps"],strict=True):
        losses[g,w]=N-sum(j for j,_ in hits)
        for p,(h,q) in zip(parts,hits,strict=True):
            counts+=test(p,h+1,8192)
    assert sum(n*(1+(g==4)) for (g,w),n in losses.items())==case["miss"]
    # A separate archive reader and weights. Work with directed rational
    # outward rounding of the *model's* binary64 masses, not a claim
    # about the distribution of any official sample.
    p=ROOT/"raw-stair"
    assert sha(p/"host.py")=="33dea0c9ab7503e7144bab03455c9568077b38c2bb26fccc855c311732411763"
    from importlib import util
    import sys
    sys.path.insert(0,str(p))
    spec=util.spec_from_file_location("dev_archive",p/"host.py")
    r=util.module_from_spec(spec)
    spec.loader.exec_module(r)
    sys.path.pop(0)
    old,_,pins=r.history()
    rows=iter(struct.iter_unpack("<IIIBB",(HERE/"trace.bin").read_bytes()))
    lanes={}
    cost=F(1)
    mass=1<<60
    def dot(x):
        return int(x*mass)
    for f,fn in enumerate(("exp","sigmoid","tanh")):
        for a,bytes0 in zip(("rv32im","thumbv6m"),(18960,20500)):
            ws=old[a,fn]
            wlist=[]
            paths=defaultdict(set)
            groups=defaultdict(list)
            for w in sorted(ws):
                w0,g,y,fee,oldfee=next(rows)
                assert w==w0
                e=(w>>23)&255
                active=(102,103,115)[f]<=e<(134,134,131)[f]
                if active:
                    paths[y==0x80000001].add(fee)
                wlist.append((w,active,fee))
                if 122<=e<131:
                    groups[w//N*N].append(ws[w][0])
            (hit,),(miss,)=tuple(paths[False]),tuple(paths[True])
            us=[0]*3
            base=[0]*3
            for w,active,fee in wlist:
                c,weights=ws[w]
                for i,wt in enumerate(weights):
                    us[i]+=dot(wt)*(hit+6 if active else fee)
                    base[i]+=(dot(wt)+1)*c
            assert len(groups)==144
            for w,oldfees in groups.items():
                sign=w//S
                count=losses[min(4,2*f+sign),w%S]
                scale=w%S//M-150
                hi=ldexp(M+w%M+N,scale)
                lo=hi-ldexp(count,scale)
                def prob(sd):
                    return erfc(lo/(sd*sqrt(2)))-erfc(hi/(sd*sqrt(2)))
                typ=(.9 if sign else .1)*prob(3) if f==0 else .4*prob(3)+.1*prob(1)
                delta=miss+min(oldfees)+1-hit
                for i,wt in enumerate((typ,F(count,N*8*78),F(count,N*8*512))):
                    us[i]+=dot(wt)*delta
            lanes[a+"/"+fn]=[base,us]
            for u,b,k in zip(us,base,(11,6,1)):
                cost*=F(u,b)**k
            if f==0:
                cost*=F(73728,65536+bytes0)**30
    assert next(rows,None) is None
    assert cost>F(9,10)**120
    approx=float(cost)**(1/120)
    assert abs(approx-case["ratio"]["8K"][6])<1e-12
    print(counts,approx)
    save("certify.json",{"driver":sha("certify.py"),"source":sha("congruence.json"),
          "trace":sha("trace.bin"),"dev":pins,"nontrivial":counts,"lanes_Q60":lanes,
          "lower_120":[str(cost.numerator),str(cost.denominator)],"ratio":approx})


if __name__=="__main__":
    main()
