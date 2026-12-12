"""Independent threshold closure for the critical overlap range of translated errors."""
import joint as j
from fractions import Fraction as F
from math import gcd

np=j.np

def verify(g,w,row):
    # Integer reconstruction of the scaled second derivative, using the
    # fractional rank within the current exponent as dyadic mantissa.
    a,b,e=row
    got=j.node(g,w,row)
    if e is None:
        assert got[-1]>65536*4096
        return got
    L=F(16383**2,8)*F(2)**(2*(w//8388608-150))
    for r,h in zip((a,b),got[2:4]):
        k,m=divmod(r,j.UNIT)
        v=j.UNIT+m
        y=v*F(2)**(k-127)/j.UNIT
        gain=1 if g<=1 else 1-3*y+2*y*y if g<=3 else 2*y*y-2
        assert abs(L*v*gain-h)<=F(1,2)
    assert got[-1]>=2+L**2*j.UNIT*(2 if g<2 else 6 if g<4 else 32)
    return got

def thresholds(case,A):
    constraints=[]
    for k,_ in j.kernels():
        m=65536
        for d in range(2,4 if case=="degree3" else 16):
            exponent=0 if case=="degree3" else 16*d-case-(d-2)*(case//2)
            if exponent<16:
                factor=pow(2,exponent)
                val=sum(w*pow(i,d,65536) for i,w in k)
                m=gcd(m,val*factor)
        width=4096*sum(abs(w) for i,w in k)//2
        period=4096*m
        if 2*width>=period:
            continue
        B=sum(w*A[i,:4] for i,w in k)
        margin=sum(abs(w)*A[i,4] for i,w in k)+np.max(abs(B[2:]),axis=0)
        lower=B[:2].min(axis=0)-margin
        upper=B[:2].max(axis=0)+margin
        mid=(lower+upper)//2
        nearest=((mid+period//2)//period)*period
        away=np.maximum(0,np.maximum(lower-nearest,nearest-upper))
        minwidth=np.minimum(62,(away+width-1)//width).astype("u1")
        if minwidth.any():
            constraints.append((sum(1<<i for i,_ in k),minwidth))
    # Each candidate set must survive the largest width demand of its subsets.
    masks=np.array([x.bit_count() for x in range(65536)])
    needed=np.zeros((17,1440),dtype="u1")
    for start in range(0,1440,160):
        cur=np.zeros((65536,160),dtype="u1")
        for mask,demand in constraints:
            np.maximum(cur[mask],demand[start:start+160],out=cur[mask])
        for dim in range(15,-1,-1):
            sub=cur.reshape(-1,2,1<<dim,160)
            np.maximum(sub[:,1],sub[:,0],out=sub[:,1])
        for z in range(17):
            needed[z,start:start+160]=cur[masks==z].min(axis=0)
    assert np.all(needed[1:]>=needed[:-1])
    return needed

def main():
    base=(j.HERE/"joint.json").read_bytes()
    doc=j.json.loads(base)
    assert doc["script"]==j.sha((j.HERE/"joint.py").read_bytes())
    keys,sets=j.old.source()
    A=np.ascontiguousarray(np.array([[verify(*keys[i//4],r) for r in rows]
                   for i,rows in enumerate(sets)],dtype=np.int64).transpose(1,2,0))
    j.old.load("screen.py")
    fee=j.old.load("price.py")
    out={"script":j.sha(j.Path(__file__).read_bytes()),"source":j.sha(base)}
    for case in ("degree3",29,30,31,32):
        required=thresholds(case,A)
        def price(width):
            cap=((required<=width).sum(axis=0)-1).tolist()
            if width in (2,61):
                assert cap==doc["cases"][str(case)][str(width)]["cap"]
                return doc["cases"][str(case)][str(width)]["prices"]["8K"]["8"]
            caps=[]
            for i,(g,w) in enumerate(keys):
                num=(64-sum(cap[i*4:i*4+4]))*16384
                caps.append([g,w,num,num])
            return fee.run(caps)["prices"]["guard/8K"][8]
        l,h=2,61
        pays={l:price(l),h:price(h)}
        assert pays[l]>.90
        if pays[h]>.90:
            l,h=h,None
        else:
            while h-l>1:
                m=(h+l)//2
                pays[m]=price(m)
                if pays[m]>.90:
                    l=m
                else:
                    h=m
        out[case]={"last_veto":l,"first_open":h,"cost":pays,"required":j.sha(required.tobytes())}
        print(case,l,h,pays,flush=True)
    raw=(j.json.dumps(out,indent=1)+"\n").encode()
    path=j.HERE/"frontier.json"
    if "--emit" in j.sys.argv:
        path.write_bytes(raw)
    else:
        assert path.read_bytes()==raw

if __name__=="__main__":
    main()
