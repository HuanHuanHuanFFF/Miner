"""At fixed reduced winding use the actual guard residues and integer carrier."""
from math import gcd,isqrt
import json
from det import HERE,N,U,save,sha
from audit import Q
from tied import prices


def bound(cell,m):
    n,v,V,K=cell
    if n<=m:
        return n,-1
    D=U*Q
    # q>=33. As in the general proof, replace the staircase bound by
    # the affine majorant and use convexity. Rebuild the threshold by
    # comparing squares, independently of tied.upper.
    def admit(h,q):
        b=m*(D+(n-1)*(q*(V-v)+61*Q)+q*61*Q)
        a=h*D-2*b
        return a<=0 or a*a*K*q<=8*b*D*61*Q
    lo,hi=m,n+1
    while lo+1<hi:
        h=(lo+hi)//2
        qmax=min(n-1,m*(n-1)//(h-m))
        if qmax>=33 and (admit(h,qmax) or admit(h,33)):
            lo=h
        else:
            hi=h
    best=(lo,0)
    # a*q is integral. In a band the inputs all have the same residue
    # modulo q. The guard allows at most 29 ticks of spread, and any
    # difference has a forced gcd with 32.
    for q in range(4,33):
        b=m*(1+((n-1)*(q*(V-v)+61*Q)+q*61*Q)//D)
        top=min(n,m*(1+(n-1)//q))
        if top<=best[0]:
            continue
        for r in range(32):
            step=gcd(r,32)
            width=32+29//step*step
            count=min(top,2*b+isqrt(8*b*width*Q//(K*q)))
            a=(q*v-r*Q)%(32*Q)
            gap=min(a,32*Q-a-q*(V-v))
            if gap>0:
                count=min(count,b+(b*width*Q)//gap)
            # Use a direct inequality for h=count+1.
            if count<top:
                h=count+1
                assert (h>b and (h-b)*gap>b*width*Q) or (
                    h>2*b and q*K*(h-2*b)**2>8*width*Q*b)
            if count>best[0]:
                best=(count,q)
    return best


def main():
    d=json.loads((HERE/"tied.json").read_bytes())
    assert d["source"]==sha("refine.json") and d["driver"]==sha("tied.py")
    doc=json.loads((HERE/"front.json").read_bytes())
    data=json.loads((HERE/"refine.json").read_bytes())["rows"]
    checks,model=prices(doc)
    assert checks["probe"]==d["probe"]
    results={}
    for m in (4096,8192,16384):
        old=d["tests"][f"61/{m}"]
        caps={}
        delta=0
        records=[]
        for (g,w,cells),prev in zip(data,old["caps"],strict=True):
            values=[]
            for c,v in zip(cells,prev,strict=True):
                h,q=bound(c,m)
                assert h<=v
                delta+=(1+(g==4))*(v-h)
                values.append([h,q])
            caps[g,w]=N-sum(h for h,_ in values)
            records.append(values)
        loss=sum(c*(1+(g==4)) for (g,w),c in caps.items())
        assert loss==old["miss"]+delta
        r=model(caps)
        results[m]={"caps":records,"additional":delta,"miss":loss,"ratio":r}
        print(m,loss,delta,r["8K"][6],r["front"][6])
    save("congruence.json",{"driver":sha("congruence.py"),"previous":sha("tied.json"),"tests":results})


if __name__=="__main__":
    main()
