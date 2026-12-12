"""Common local Schwarzian flow. Prove actual dyadic coefficients, not a sampled fit."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from importlib import util
import json
from math import comb,factorial
from pathlib import Path
import struct

HERE=Path(__file__).resolve().parent
M,Q,S,N=1<<23,1<<32,1<<31,1<<19
BASE=125*M
FN=("exp","sigmoid","tanh")
ARCH=("rv32im","thumbv6m")
MODES=("direct","fold")


def digest(b):
    return sha256(b).hexdigest()


def sha(n):
    return digest((HERE/n).read_bytes())


def save(n,d):
    (HERE/n).write_bytes((json.dumps(d,indent=2)+"\n").encode())


def prior():
    path=HERE.parent/"cubic-fork/synth.py"
    assert sha(path)=="f8b1feef35f8fa2dbf772bea0acf929b4e90270135b878b197d303e93d73d588"
    spec=util.spec_from_file_location("old",path)
    module=util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def times(a,b):
    c=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):
            c[i+j]+=x*y
    return c


def derivatives(g):
    p=([0,1],[0,-1],[0,1,-1],[0,-1,1],[1,0,-1])[g]
    yield [0,1]
    y=p
    for _ in range(9):
        yield y
        y=times([j*v for j,v in enumerate(y) if j],p)


def bounds(p,lo,hi):
    # Power -> Bernstein on [lo,hi]. Retain exact signs including near the two tails.
    n=len(p)-1
    coef=[sum(p[k]*comb(k,j)*lo**(k-j) for k in range(j,n+1))*(hi-lo)**j/comb(n,j)
          for j in range(n+1)]
    grid=[sum(coef[j]*comb(i,j) for j in range(i+1)) for i in range(n+1)]
    return min(grid),max(grid)


def norm(p):
    # Dyadic endpoints and coefficients, one 2^76 outward model for speed.
    scale=1<<76
    poly=[F(round(v*scale),scale) for v in p]
    return max(abs(y) for i in range(-8,8) for y in bounds(poly,F(i,16),F(i+1,16)))+F(9,scale)


def chart(g,i,image):
    w=BASE+i*N+(S if g&1 else 0)
    e=i//16-2
    width=F(2)**e/16
    x=F(2)**e+(i%16+F(1,2))*width
    mid=image(g,x)
    edges=image(g,x-width/2)+image(g,x+width/2)
    E=next(k for k in range(-10,9) if F(2)**k<=min(edges)<F(2)**(k+1))
    row={"g":g,"i":i,"first":w,"E":E}
    if max(edges)>=F(2)**(E+1):
        return row|{"seam":True},[(0,)*5]*2
    scale=1<<(31-E)
    coeff=[]
    for j,p in enumerate(derivatives(g)):
        pair=(min(edges),max(edges)) if j==9 else mid
        a,b=bounds(list(map(F,p)),*pair)
        coeff.append((a*scale*width**j/factorial(j),b*scale*width**j/factorial(j)))
    T=[(lo+hi)/2 for lo,hi in coeff[:9]]
    rem=sum((hi-lo)/2**(j+1) for j,(lo,hi) in enumerate(coeff[:9]))
    rem+=max(map(abs,coeff[9]))/512
    offset=(126+E)*M
    H=offset+round(T[0]/256)-M
    P=round(T[0]+256*(offset-H)+144)
    pair=[]
    row["modes"]=[]
    for k in range(2):
        alpha=T[1]
        beta=T[2]/alpha
        gamma=-(width*(2 if g==4 else 1))**2/12
        assert abs(T[3]-alpha*(beta**2+gamma))<F(1,1<<52)
        err5=T[5]-alpha*(gamma**2+3*beta*beta*gamma)
        assert abs(err5-alpha*(beta**4+(width*(2 if g==4 else 1))**4/720))<F(1,1<<51)
        A0=alpha-5*k*err5/256
        b=T[2]/A0
        c=(T[3]+5*k*err5/16)/A0-b*b
        A,B,C=round(A0),round(Q*b),round(Q*c)
        v=[0,F(B,Q),F(C,Q)]
        v2=times(v,v)
        z=times([1,*v[1:]],[1,*v2[1:]])
        model=[P+256*(H-offset)-144,*(A*a for a in z),0]
        assert len(model)==len(T)
        fit=norm([x-y for x,y in zip(T,model)])
        # Maximum |v| before or after floors, in real units.
        V=F(2*abs(B)+abs(C)+6,4*Q)
        m=F(abs(A),2)
        ds=2+V+m*F(3,2*Q)
        dh=F(1,Q)*(1+3*V)
        error=fit+rem+ds*(1+V*V+F(1,Q))+m*(1+V)*dh+1
        # v*v has its own downward truncation, then the two outer high products.
        peak=(m+1)*(1+V)+1
        radius=peak*(1+V*V+F(1,Q))+1
        assert max(abs(A),abs(B)+abs(C)//2+2,abs(C),Q*V,peak,Q*V*V+1,radius)<S
        assert 0<P-radius<P+radius<Q
        ok=error<16
        row["modes"].append({"live":ok,"fit_micro":1+int(fit*10**6),"tail_micro":1+int(rem*10**6),
                             "total_micro":1+int(error*10**6),"radius":int(radius)+1})
        pair.append((H,P,A,B,C) if ok else (0,)*5)
    return row,pair


def make():
    h=prior()
    banks=[[],[]]
    rows=[]
    for g in range(5):
        for i in range(64):
            r,both=chart(g,i,h.image)
            rows.append(r)
            for t,x in zip(banks,both):
                t.append(x)
    summary=[]
    files={}
    for k,label in enumerate(MODES):
        active=[r for r in rows if not r.get("seam") and r["modes"][k]["live"]]
        cells=banks[k]
        table=b"".join(struct.pack("<IIiii",*v) for v in cells)
        src=("static const struct cell "+label+"[320] = {\n"+
             "".join("  {%du,%du,%d,%d,%d},\n"%v for v in cells)+"};\n").encode()
        files[label+".bin"]=table
        files[label+".inc"]=src
        summary.append({"name":label,"live":len(active),"charts":dict(Counter(r["g"] for r in active)),
                        "max_micro":max(r["modes"][k]["total_micro"] for r in active)})
    return files,{"driver":sha("solve.py"),"plan":sha("PLAN.md"),"files":{n:digest(v) for n,v in files.items()},
                  "seams":sum(int(r.get("seam",False)) for r in rows),"summary":summary,"rows":rows}


if __name__=="__main__":
    files,d=make()
    for n,b in files.items():
        (HERE/n).write_bytes(b)
    save("design.json",d)
    print(d["seams"],d["summary"])
