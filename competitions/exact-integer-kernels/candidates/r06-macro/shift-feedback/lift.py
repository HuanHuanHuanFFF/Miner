"""Integer-moment certificates on the previously verified complete suffix partition."""
from pathlib import Path
import sys,os,gzip,json
from hashlib import sha256
from importlib import util
from math import lcm,prod,gcd
from itertools import combinations
os.environ["OPENBLAS_NUM_THREADS"]=os.environ["OMP_NUM_THREADS"]="1"
import numpy as np

HERE=Path(__file__).resolve().parent
OLD=HERE.parent/"terminal-shift"
PINS={"screen.py":"6854088c44e62acbce1b51f260fa6dc5eb6c6c73497521db8bae800f1a9739bd",
      "price.py":"44613e48bf87bf439bffd167084e5f96dbbd6cae4e58d36011ef481c3d177b7f",
      "determinants.jsonl.gz":"db57a3c3ab7deb83d8d01885b6995aa4b07a4cb2e26212f7d47220ae5675b67f"}
K=4096
CASES=(25,26,27,28,"degree2","degree3")

def sha(b):
    return sha256(b).hexdigest()

def load(n):
    p=OLD/n
    assert sha(p.read_bytes())==PINS[n]
    s=util.spec_from_file_location(p.stem,p)
    m=util.module_from_spec(s)
    sys.modules[p.stem]=m
    s.loader.exec_module(m)
    return m

def source():
    data=(OLD/"determinants.jsonl.gz").read_bytes()
    assert sha(data)==PINS["determinants.jsonl.gz"]
    rows=[json.loads(line) for line in gzip.decompress(data).splitlines()]
    assert len(rows)==360
    points=[a for _,_,ps,_ in rows for a in zip(*ps)]
    assert len(points)==1440
    return [(g,w) for g,w,*_ in rows],points

def weights():
    for n in (3,4,5):
        for xs in combinations(range(16),n):
            den=[prod(x-y for y in xs if x!=y) for x in xs]
            ps=[lcm(*den)//d for d in den]
            assert gcd(*ps)==1 and sum(ps)==0
            if 61*sum(abs(p) for p in ps)>=65536:
                continue
            yield xs,ps

def power(xs,ps,case):
    a=16
    for j in range(2,8):
        if isinstance(case,str):
            if j>int(case[-1]):
                break
            v=0
        else:
            v=16*j-j*case//2
            if v>=16:
                break
        m=sum(p*x**j for p,x in zip(ps,xs))
        if m:
            a=min(a,v+(m&-m).bit_length()-1)
    return a

def caps(points,case):
    A=np.array([[(l,h,q if q!=None else 1<<31) for l,h,q in a] for a in points],dtype=np.int64)
    assert A.min()>=0 and A.max() < 1<<49
    A=np.ascontiguousarray(A.transpose((1,2,0)))
    blocked=np.zeros((65536,23),np.uint64)
    record={}
    for xs,ps in weights():
        k=power(xs,ps,case)
        radius=sum(abs(p) for p in ps)//2*61*K
        mod=K<<k
        if radius*2>=mod:
            continue
        # Common interpolation parameter for all nodes; omit any uncertain node.
        a,b=sum(p*A[x,:2] for x,p in zip(xs,ps))
        err=sum(abs(p)*A[x,2] for x,p in zip(xs,ps))
        x=np.minimum(a,b)-err-radius
        y=np.maximum(a,b)+err+radius
        bad=((x-1)>>(12+k))==(y>>(12+k))
        mask=sum(1<<i for i in xs)
        assert not blocked[mask].any()
        blocked[mask]=np.packbits(np.pad(bad,(0,32)),bitorder="little").view("<u8")
        record[len(xs)]=record.get(len(xs),0)+int(bad.sum())
    # Upward closure: a set is impossible if any of its subsets is.
    proof=sha(blocked.tobytes())
    for i in range(16):
        z=blocked.reshape(-1,2,1<<i,23)
        z[:,1]|=z[:,0]
    counts=np.array([i.bit_count() for i in range(65536)],np.uint8)
    out=np.zeros(len(points),int)
    for k in range(16,0,-1):
        z=np.bitwise_or.reduce(~blocked[counts==k],axis=0)
        out+=np.unpackbits(z.view("u1"),bitorder="little")[:len(out)]
    return out.tolist(),record,proof

def main():
    rows,points=source()
    load("screen.py")
    price=load("price.py")
    store={"pins":PINS,"driver":sha(Path(__file__).read_bytes()),
           "plan":sha((HERE/"PLAN.md").read_bytes()),"keys":rows,"cases":{}}
    for d in CASES:
        counts,edges,proof=caps(points,d)
        lost=[(64-sum(counts[4*i:4*i+4]))*16384 for i in range(len(rows))]
        data=[[g,w,k,k] for (g,w),k in zip(rows,lost)]
        per=[sum(k for g,w,k,_ in data if g==j)*(1+(j==4)) for j in range(5)]
        r=price.run(data)
        results={}
        for key,sizes in [("front",[5508,5372]),("8K",[8192]*2)]:
            def val(cost):
                ins=prod(((b+cost*z+q)/a)**(e/6) for cell in r["lanes"].values()
                         for a,b,z,q,e in zip(*cell["means"],cell["loss"][0],(.55,.30,.05)))
                return ins*prod((65536+x)/(65536+y) for x,y in zip(sizes,price.OLD))**.25
            nums=[val(c) for c in range(9)]
            assert abs(nums[-1]-r["prices"]["guard/"+key][8])<1e-12
            results[key]=nums
        store["cases"][str(d)]={"allowed":counts,"counts":edges,"hash":proof,
             "per":per,"loss":sum(per),"ratios":results}
        print(d,edges,sum(per),[round(x,6) for x in results["8K"]],flush=True)
    raw=(json.dumps(store,separators=(",",":"))+"\n").encode()
    if "--emit" in sys.argv:
        (HERE/"result.json").write_bytes(raw)
    else:
        assert raw==(HERE/"result.json").read_bytes()

if __name__=="__main__":
    main()
