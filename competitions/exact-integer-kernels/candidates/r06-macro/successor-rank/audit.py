"""Enumerate transition spacings directly; verify the pair upper bounds, not the search."""
from fractions import Fraction as F
from math import isqrt
from bound import HERE,U,N,P,load,sha,save,tied


def all_steps():
    # Fixed lag: set of possible *signed* changes for an ordinary
    # or signed upper-bit extraction. Enumerate every integer rotation.
    count=0
    largest=F()
    product=0
    for j in range(1,14):
        T=1<<j
        for a in range(T):
            ds={t for t in (a,a+1,a-T,a+1-T) if 0<abs(t)<T}
            product=max(product,max(256*abs(d)*(T-1-abs(d)) for d in ds))
            if T>512:
                largest=max(largest,sum(F(1,2*abs(d)) for d in ds))
            count+=1
    assert product+890<U and largest<=F(3,4)+F(1,511)
    return count,largest,product


def main():
    proof=load("successor-rank/bound.json")
    assert proof["source"]==sha("bound.py")
    geo=load("winding-rank/refine.json")["rows"]
    parent=load("winding-rank/tied.json")
    assert parent["exclusions"][0]==396 and parent["exclusions"][1]>0
    count,k,product=all_steps()
    checks=ties=0
    losses={}
    for r,(g,w,cells) in zip(proof["parts"],geo,strict=True):
        assert r[:2]==[g,w]
        sum_cap=0
        for (linear,options,combined),(n,v,V,K) in zip(r[2],cells,strict=True):
            a=linear+1
            if a<=n:
                # Bound sum_{d<L} min(n-d,4+4*122/(Kd)) using the
                # same dyadic lower d, without integer square roots.
                pairs=0
                width=1
                while width<n:
                    b=min(n,2*width)
                    upper=(b-width)*4*(1+(122*P)//(K*width))
                    raw=(b-width)*(2*n-b-width+1)//2
                    pairs+=min(upper,raw)
                    width=b
                assert a*(a-1)>2*pairs
            needed=0
            best=n
            for lag,states,cap,upper in options:
                span=F((V-v)*lag,P)+122
                assert span<=890
                needed+=int(4+span*k)
                assert max(512,needed)<=states
                tied.check(n,v,V,K,cap+1,states,61,True,lambda q:q>3)
                # To avoid being a start, an accepted index must be
                # followed by at least lag absences, except at the end.
                if upper<n:
                    h=upper+1
                    assert (h-cap-1)*lag>n-h
                    ties+=1
                best=min(best,upper)
                checks+=1
            assert combined==max(linear,best)
            sum_cap+=combined
        assert r[-1]==min(r[3],max(r[4],N-sum_cap))
        losses[g,w]=r[-1]
    n=sum(loss*(1+(g==4)) for (g,w),loss in losses.items())
    assert n==proof["stats"]["joint"]["loss"]
    # Recompute weighted expenses with the second public loader and
    # layer capacities, keeping each selected arithmetic budget fixed.
    import sys
    sys.path.insert(0,str(HERE.parent/"phase-planes"))
    from allocation import cross,placement
    archive,_,pins=cross()
    bases=load("phase-planes/allocation.json")
    assert pins==bases["dev"]
    doc=load("winding-rank/front.json")
    lanes=[]
    for name,base,fee,active,_ in bases["lanes"]:
        arch,fn=name.split("-")
        f=("exp","sigmoid","tanh").index(fn)
        vals=archive[arch,fn]
        prices=doc["targets"][name]["paths"]
        delta=1+int(next(iter(prices["miss"])))-int(next(iter(prices["hit"])))
        segments={}
        for x in sorted(vals):
            if 122<=x>>23&255<131:
                segments.setdefault(x//N*N,[]).append(vals[x][0]+delta)
        assert len(segments)==144
        total=[0]*3
        for x,fees in segments.items():
            lost=losses[min(4,2*f+(x>>31)),x%(1<<31)]
            total=[u+v for u,v in zip(total,placement(f,x,lost,fees))]
        lanes.append([base,fee,active,total])
    costs={}
    for budget in (2,3,4):
        z=F(73728**2,84496*86036)**30
        for lane in lanes:
            for a,b,h,u,m in zip(*lane,(11,6,1)):
                z*=F(b+budget*h+u,a)**m
        costs[budget]=[float(z)**(1/120),z>F(9,10)**120]
    print(n,checks,ties,count,k,product,costs)
    save("audit.json",{"driver":sha("audit.py"),"source":sha("bound.json"),"loss":n,
                       "tests":checks,"strict":ties,"steps":count,"max_harmonic":str(k),
                       "max_span":product,"lanes_Q60":lanes,"scores":costs})


if __name__=="__main__":
    main()
