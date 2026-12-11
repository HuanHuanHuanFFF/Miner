"""Read the serialized cells; reconstruct the uniform certificate independently."""
from decimal import Decimal,localcontext
from fractions import Fraction as F
from math import factorial
import gzip
import json
import struct

from models import HERE,Q,N,S,U,FN,MODES,BASE,sha,save,digest
from price import run as price


def interval(f,w):
    with localcontext() as c:
        c.prec=92
        x=Decimal(1)+Decimal(w&0x7fffff)/Decimal(1<<23)
        assert F(x)==1+F(w&0x7fffff,1<<23)
        if f==2:
            x=2*x
        elif bool(w&S)!=(f==1):
            x=-x
        b=x.exp()
        fn=(lambda z:z,lambda z:1/(1+z),lambda z:(z-1)/(z+1))[f]
        return sorted(fn(F(z)) for z in (b.next_minus(),b.next_plus()))


def derivatives(f,neg):
    if f==0:
        return [[0,(-1 if neg else 1)**i] for i in range(5)]
    if f==2:
        return [[0,1],[1,0,-1],[0,-2,0,2],[-2,0,8,0,-6],[0,16,0,-40,0,24]]
    poly=[[0,1],[0,1,-1],[0,1,-3,2],[0,1,-7,12,-6],[0,1,-15,50,-60,24]]
    return [[v*(-1 if neg and i&1 else 1) for v in p] for i,p in enumerate(poly)]


def proof(d):
    tables=[list(struct.iter_unpack(fmt,(HERE/(n+".bin")).read_bytes()))
            for fmt,n in zip(("<IIii","<Iii"),MODES)]
    counts=[0,0]
    maxima=[F(0),F(0)]
    for r in d["rows"]:
        f,w=r["f"],r["w"]
        sign=int(w>=S)
        polynomials=derivatives(f,sign)
        l,h=interval(f,w),interval(f,w+N-1)
        span=[min(l+h),max(l+h)]
        for k,ix in enumerate(r["index"]):
            index=256*f+((w>>16)&127) if k and f==2 else 256*f+((w>>24)^((w>>16)&255))
            assert ix==index
            cell=tables[k][ix]
            if not any(cell):
                assert r["status"][k]=="seam"
                assert any(span[0]<F(2)**i<span[1] for i in range(-5,5))
                continue
            e=r["exp"]
            assert F(2)**e<span[0]<span[1]<F(2)**(e+1)
            def bounds(i,pair):
                a=sum(v*pair[v<0]**j for j,v in enumerate(polynomials[i]))
                b=sum(v*pair[v>=0]**j for j,v in enumerate(polynomials[i]))
                return (max(abs(a),abs(b)) if i==4 else (a,b))
            mid=interval(f,w+Q)
            T=[[val*(1<<(31-e))/(factorial(i)*256**i) for val in bounds(i,mid)] for i in range(4)]
            tail=bounds(4,span)*(1<<(31-e))/(24*256**4)
            H,b,l0,c=(BASE[2*f+sign],*cell) if k else cell
            A=struct.unpack("<h",struct.pack("<H",(c if k else H)&65535))[0]
            off=((126+e)<<23)+(S if f==2 and sign else 0)
            cubic=F(A,16) if f==0 else F(A,8) if f==2 else F(0)
            # Bound the actual coefficients as stored, subtract the exact
            # cubic discrepancy times (u^3 - 3u/4), and bound the rest.
            bound=tail+2+F(1,Q)
            bound+=max(abs(t-(b-136+256*(H-off))) for t in T[0])
            bound+=max(abs(t-(A*Q+F(l0,Q)-F(1,2))+F(3,4)*(r-cubic)) for t in T[1] for r in T[3])
            bound+=max(abs(t-(F(c,Q)-F(1,2))) for t in T[2])
            bound+=max(abs(t-cubic) for t in T[3])/4
            assert bound<8
            maxima[k]=max(bound,maxima[k])
            counts[k]+=1
    return counts,[int(v*10**6)+1 for v in maxima]


def replay():
    load=lambda n:json.loads((HERE/(n+".json")).read_bytes())
    d,h,t=map(load,("design","host","target"))
    assert sha("models.py")==d["driver"] and sha("PLAN.md")==d["plan"]
    assert all(sha(n)==z for n,z in d["files"].items())
    assert json.loads(json.dumps(price()))==load("price")
    counts,bounds=proof(d)
    assert counts==[764,764]
    assert list(map(sum,zip(*h["rows"].values())))==h["total"]
    host,trace=[gzip.decompress((HERE/(n+".jsonl.gz")).read_bytes()) for n in ("host","trace")]
    assert digest(host)==h["plain"] and digest(trace)==t["plain"]
    for a,b in zip(map(json.loads,host.splitlines()),map(json.loads,trace.splitlines()),strict=True):
        assert a==b[:6] and all(x in (a[3],0) for x in a[4:])
    assert len(host.splitlines())==h["probes"]
    return {"driver":sha("replay.py"),"sources":{n:sha(n+".json") for n in ("design","host","target","price")},
            "live":counts,"certified_max_microticks":bounds,"paired_replay_words":h["probes"]}


if __name__=="__main__":
    r=replay()
    save("audit.json",r)
    print(r["live"],r["certified_max_microticks"],r["paired_replay_words"])
