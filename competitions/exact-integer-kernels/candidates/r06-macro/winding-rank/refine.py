"""Count the admissible residue channels of the common winding, using local curvature."""
from fractions import Fraction as F
from decimal import Decimal as D,localcontext
from math import isqrt,ceil
from det import HERE,ROOT,N,U,api,sha,save

M=1<<23
P=1<<120


def knot(g,w):
    e=(w>>23)-127
    x=F(M+w%M,1<<(23-e))
    with localcontext() as c:
        c.prec=85
        v=(D(x.numerator)/D(x.denominator)*(2 if g==4 else 1)).exp()
        l,h=map(F,(v.next_minus(),v.next_plus()))
    def proj(z):
        return (z,1/z,z/(1+z),1/(1+z),(z-1)/(z+1))[g]
    a,b=sorted((proj(l),proj(h)))
    j=a.numerator.bit_length()-a.denominator.bit_length()
    if a<F(2)**j:
        j-=1
    assert F(2)**j<=a<b<F(2)**(j+1)
    # Quantize only the geometric enclosure outward.
    L,H=F(a*P//1,P),F(ceil(b*P),P)
    if g<=1:
        s,t,k=L,H,L
    elif g<=3:
        assert L>F(1,2) or H<F(1,2)
        s=L*(1-H)
        t=H*(1-L)
        k=s*min(abs(1-2*L),abs(1-2*H))
    else:
        s,t=1-H*H,1-L*L
        k=2*L*s
    return j,s*32*F(2)**(e-j),t*32*F(2)**(e-j),k*32*F(2)**(2*e-23-j)


def geom(g,w,n):
    a,b=knot(g,w),knot(g,w+n-1)
    assert a[0]==b[0]
    l,h,k=min(a[1],b[1]),max(a[2],b[2]),min(a[3],b[3])
    assert 0<l<h and k>0
    return (n,int(l*P),ceil(h*P),int(k*P))


def tighter(part,m,W,integral):
    n,v,V,K=part
    if m>=n:
        return n
    # q is the reduced denominator of the winding on the shortest
    # equal-state pair. The numerator's coprimality fixes input mod q.
    def fixed(q):
        b=m*(1+((n-1)*(q*(V-v)+W*P)+q*W*P)//(P*U))
        total=2*b+isqrt(8*W*b*P//(K*q))
        if integral:
            a=(q*v)%P
            z=min(a,P-a-q*(V-v))
            if z>0:
                # |F' - a| >= z/(P*q) gives one monotone wing.
                total=min(total,b+(b*W*P)//z)
        return total
    def large(q):
        # Affine + sqrt(a + b/q) is convex on q>0. Drop floor to use
        # the endpoint bound only beyond the exact small denominators.
        D=P*U
        A=m*(D+(n-1)*(q*(V-v)+W*P)+q*W*P)
        return (2*A+isqrt(8*W*A*P*D//(K*q)))//D
    cap=0
    for q in range(1,33):
        # With q residues every same-state gap is not necessarily
        # divisible by q, but the *shortest* one certainly is.
        cap=max(cap,min(fixed(q),m*(1+(n-1)//q)))
    lo,hi=m,n+1
    at33=large(33)
    while lo+1<hi:
        mid=(lo+hi)//2
        d=min(n-1,m*(n-1)//(mid-m))
        if mid<=cap or (d>=33 and mid<=max(at33,large(d))):
            lo=mid
        else:
            hi=mid
    return lo


def main():
    p=api()
    p.load("terminal-shift/screen.py")
    pr=p.load("terminal-shift/price.py")
    rows=[]
    for g,w,parts in p.pieces():
        cells=[]
        for n,v,V,K in parts:
            cells.append(geom(g,w+sum(c[0] for c in cells),n))
        rows.append([g,w,cells])
    results={}
    for W in (61,2):
        for integral in (False,True):
            for m in (512,1024,2048,4096,8192):
                caps=[]
                losses=[]
                for g,w,cells in rows:
                    c=[tighter(x,m,W,integral) for x in cells]
                    caps.append(c)
                    losses.append([g,w,N-sum(c)])
                record=p.charge(pr,losses)
                results[f"{W}/{int(integral)}/{m}"]={"caps":caps,"cost":record}
                print(W,int(integral),m,record["miss"],[round(record["ratio"]["8K"][k],6) for k in (4,6,8)],flush=True)
    save("refine.json",{"driver":sha("refine.py"),"first":sha("det.json"),
                        "format":"n v V K, magnitudes in Q120", "rows":rows,"cases":results})


if __name__=="__main__":
    main()
