"""Joint curvature envelopes; dual annihilators with a dyadic path budget."""
from pathlib import Path
from fractions import Fraction as F
from itertools import combinations_with_replacement
from importlib import util
from hashlib import sha256
from math import gcd
import sys,json

HERE=Path(__file__).resolve().parent
SRC=HERE.parent/"shift-feedback/lift.py"
PIN="0c2a21a8f0f8d1b67871f695ff4e7992028606ec663f07638674016d3471020b"
def sha(data):
    return sha256(data).hexdigest()
assert sha(SRC.read_bytes())==PIN
spec=util.spec_from_file_location("lift",SRC)
old=util.module_from_spec(spec)
spec.loader.exec_module(old)
np=old.np
K=4096
UNIT=32*K*(1<<23)
CASES=("degree3",27,28,29,30,31,32)

def node(g,w,r):
    a,b,allow=r
    if allow is None:
        return (0,0,0,0,1<<30)
    e=(w>>23)-127
    i=a//UNIT
    assert b//UNIT==i
    E=i-127
    # x(t) has a fixed step. L is the secant interpolation factor for
    # the second derivative already expressed per unit of the true x.
    L=(F(16383)*F(2)**(e-23))**2/8
    def scaled(q):
        y=(1+F(q%UNIT,UNIT))*F(2)**E
        if g<2:
            d=y
        elif g<4:
            d=y*(1-y)*(1-2*y)
        else:
            d=-2*y*(1-y*y)
        return round(L*UNIT*d/F(2)**E)
    # 1 tick for the endpoint rank, <=1 for changing y and rounding
    # the D2 sample. Last term bounds the interpolation error on D2.
    remainder=L*L*UNIT*(2 if g<2 else 6 if g<4 else 32)
    return a,b,scaled(a),scaled(b),2-(-remainder//1)

def kernels():
    seen=set()
    for points,ws in old.weights():
        sign=1 if ws[0]>0 else -1
        k=tuple((x,v*sign) for x,v in zip(points,ws))
        seen.add(k)
        yield k,"exact"
    for d in range(2,7):
        for hs in combinations_with_replacement(range(1,17-d),d):
            if sum(hs)>15:
                continue
            v=[1]
            for h in hs:
                v=[a-b for a,b in zip(v+[0]*h,[0]*h+v)]
            for lo in range(17-len(v)):
                k=tuple((lo+i,b) for i,b in enumerate(v) if b)
                if k not in seen:
                    seen.add(k)
                    yield k,"mixed"

def modulus(mom,case):
    if case=="degree3":
        return gcd(65536,mom[2],mom[3])
    a=65536
    for j in range(2,16):
        power=16*j-case-(j-2)*(case//2)
        if power>=16:
            break
        a=gcd(a,mom[j]<<power)
    return a

def intervals(data,k):
    block=sum(w*data[i,:4] for i,w in k)
    a,b,c,d=block
    err=np.maximum(abs(c),abs(d))+sum(abs(w)*data[i,4] for i,w in k)
    return np.minimum(a,b)-err,np.maximum(a,b)+err

def cuts(cand,case):
    bad=np.zeros((65536,23),np.uint64)
    out={}
    for width in (61,2):
        totals=[0,0]
        sample=None
        for typ,k,mask,ms,n,l,r in cand:
            period=ms[case]
            if 2*width*n>=period:
                continue
            b=(period*K).bit_length()-1
            lo,hi=l-width*n*K,r+width*n*K
            test=((lo-1)>>b)==(hi>>b)
            count=int(test.sum())
            if not count:
                continue
            bad[mask]|=np.packbits(np.pad(test,(0,32)),bitorder="little").view("<u8")
            totals[int(typ=="mixed")]+=count
            if sample is None:
                i=int(np.argmax(test))
                sample=[i,k,int(lo[i]),int(hi[i]),period*K]
        # Strict is a subset of the ordinary guard. Reuse the previous
        # upward closure, then OR in the additional forbidden supports.
        for j in range(16):
            view=bad.reshape(-1,2,1<<j,23)
            view[:,1]|=view[:,0]
        sizes=np.arange(65536,dtype=np.uint16)
        cnt=np.array([int(i).bit_count() for i in sizes],dtype=np.uint8)
        cap=np.zeros(1440,dtype=np.int32)
        for j in range(1,17):
            valid=np.bitwise_or.reduce(~bad[cnt==j],axis=0)
            cap+=np.unpackbits(valid.view("u1"),bitorder="little")[:1440]
        out[width]={"cap":cap.tolist(),"veto":totals,"example":sample}
    return out

def main():
    keys,groups=old.source()
    data=np.ascontiguousarray(np.array([[node(*keys[i//4],row) for row in ps]
                        for i,ps in enumerate(groups)],dtype=np.int64).transpose(1,2,0))
    assert data.max()<1<<48 and data.min()>-(1<<48)
    cand=[]
    for k,t in kernels():
        mom=[sum(w*(i**d) for i,w in k) for d in range(16)]
        assert mom[0]==mom[1]==0
        ms={case:modulus(mom,case) for case in CASES}
        n=sum(w for i,w in k if w>0)
        assert n<=537
        if max(ms.values())<=4*n:
            continue
        lo,hi=intervals(data,k)
        cand.append((t,k,sum(1<<i for i,w in k),ms,n,lo,hi))
    old.load("screen.py")
    price=old.load("price.py")
    doc={"plan":sha((HERE/"PLAN.md").read_bytes()),"script":sha(Path(__file__).read_bytes()),
         "lift":PIN,"pins":old.PINS,"kernels":len(cand),"cases":{}}
    for case in CASES:
        d=cuts(cand,case)
        caps=[]
        for i,(g,w) in enumerate(keys):
            loss=[(64-sum(d[k]["cap"][4*i:4*i+4]))<<14 for k in (61,2)]
            caps.append([g,w,*loss])
        bill=price.run(caps)
        for ix,(k,tag) in enumerate(((61,"guard"),(2,"strict"))):
            result=d[k]
            result["per"]=per=[sum(q[ix+2] for q in caps if q[0]==j)*(1+(j==4)) for j in range(5)]
            result["lost"]=sum(per)
            result["prices"]={j:bill["prices"][tag+"/"+j] for j in ("front","8K")}
            print(case,k,sum(per),result["veto"],round(result["prices"]["8K"][8],6),flush=True)
        doc["cases"][case]=d
    raw=(json.dumps(doc,separators=(",",":"))+"\n").encode()
    f=HERE/"joint.json"
    if "--emit" in sys.argv:
        f.write_bytes(raw)
    else:
        assert f.read_bytes()==raw

if __name__=="__main__":
    main()
