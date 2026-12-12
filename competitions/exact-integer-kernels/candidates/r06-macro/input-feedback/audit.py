"""Independent endpoint enclosures and one-too-many-hit contradictions."""
from datetime import datetime
from decimal import Decimal,localcontext
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
N,M,U,B=2**20,2**23,2**32,2**192


def sha(n):
    return sha256((HERE/n).read_bytes()).hexdigest()


def raw(g,w):
    e=w//M%256-127
    with localcontext() as c:
        c.prec=96
        x=Decimal(M+w%M)*Decimal(2)**(e-23)
        z=(2*x if g==4 else -x if g&1 else x).exp()
        lo,hi=F(z.next_minus()),F(z.next_plus())
    for t in (lo,hi):
        yield t if g<2 else t/(1+t) if g<4 else (t-1)/(t+1)


def check(g,seq,c):
    l,h,b,n,v,V,K=c
    assert n==h-l+1 and v>0 and K>0 and seq==l
    e=l//M%256-127
    for w in [l,h]:
        for y in raw(g,w):
            assert F(2)**b < y < F(2)**(b+1)
            if g in (2,3):
                assert (y<F(1,2))==(g==3)
            a=y if g<2 else y-y*y if g<4 else 1-y*y
            k=a*(1 if g<2 else abs(1-2*y) if g<4 else 2*y)
            assert v<=a*2**(197+e-b)<=V
            assert K<=k*2**(174+2*e-b)
    return h+1


def contradict(piece,r,h):
    n,v,V,K=piece[3:]
    W=2**(32-r)+60
    # h = proposed cap + 1. Recover an admissible index lag by checking
    # m*(U-W-(n-1)*spread) > (n-1)*W, without a square root.
    diff=(U-W)*B-(n-1)*(V-v)
    assert diff>0 and n*V+W*B<U*B//2
    m=((n-1)*B*W+diff)//diff
    assert 0<m<h and (n-1)*(m*(V-v)+W*B)<(U-W)*m*B
    d=min(n-1,(n-1)*m//(h-m))
    # If all possible d fail this strict inequality, h is impossible.
    assert h>d and (h*h-2*h*d)*K>8*W*B


if __name__=="__main__":
    doc=json.loads((HERE/"bound.json").read_bytes())
    assert sha("bound.py")==doc["script"] and sha("PLAN.md")==doc["plan"]
    seen=set()
    count=tests=nonzero=0
    for g,w,parts in doc["geometry"]:
        assert (g,w) not in seen
        seen.add((g,w))
        first=w+((g%2)<<31)
        pos=first
        for p in parts:
            pos=check(g,pos,p)
            count+=1
        assert pos-first==N
    assert seen=={(g,w) for g in range(5) for w in range(122*M,131*M,N)}
    for r,data in doc["tests"].items():
        miss=[0]*5
        for (g,w,parts),hs in zip(doc["geometry"],data["caps"],strict=True):
            for p,h in zip(parts,hs,strict=True):
                assert 0<=h<=p[3]
                tests+=1
                if h<p[3]:
                    contradict(p,int(r),h+1)
                    nonzero+=1
                miss[g]+=(p[3]-h)*(1+(g==4))
        assert miss==data["by"] and sum(miss)==data["miss"]
    out={"time":datetime.now().astimezone().isoformat(timespec="seconds"),
         "driver":sha("audit.py"),"proof":sha("bound.json"),"pieces":count,
         "checks":tests,"strict_contradictions":nonzero,"scope":"geometry, caps, tallies only"}
    (HERE/"audit.json").write_bytes((json.dumps(out,indent=2)+"\n").encode())
    print(out)
