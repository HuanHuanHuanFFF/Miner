"""Independent integer projection and antichain replay on all four suffix intervals."""
from hashlib import sha256
from importlib import util
from math import gcd
import json
import sys
from planes import HERE,ROOT,j,np,sha,save,planes


def verify(yy,bits,nodes,targets):
    # Re-evaluate all six monomials explicitly. Check rejection by
    # measuring distance to the closest multiple, not floor equality.
    blocked=np.zeros((65536,2,180),dtype=np.uint8)
    for k,n,period in planes(yy):
        M=1<<bits
        for u,v in ((0,0),(1,0),(0,1),(2,0),(1,1),(0,2)):
            M=gcd(M,sum(w*i**u*yy[i]**v for i,w in k))
        assert M==min(period,1<<bits) and n*2==sum(abs(w) for i,w in k)
        if M<=4*n:
            continue
        p=M*4096
        idx=sum(1<<i for i,w in k)
        a,b,c,d=sum(w*nodes[i,:4] for i,w in k)
        tail=sum(abs(w)*nodes[i,4] for i,w in k)+np.maximum(abs(c),abs(d))
        # Twice-center and doubled radius use integers even for odd spans.
        dist=abs((a+b+p)%(2*p)-p)
        space=dist-abs(a-b)-2*tail
        for t,W in enumerate((61,2)):
            blocked[idx,t]|=np.packbits(space>2*W*4096*n)
    # Binary subset DP in the opposite order, bytes in big-bit order.
    for b in range(15,-1,-1):
        view=blocked.reshape(-1,2,1<<b,360)
        view[:,1]|=view[:,0]
    # If there is any support of size z then every smaller size also works.
    lut=np.array([int(x).bit_count() for x in range(65536)])
    out=np.zeros((2,1440),dtype="u1")
    for z in range(16,0,-1):
        feasible=np.unpackbits(~np.bitwise_and.reduce(blocked[lut==z],axis=0),axis=1)
        out=np.maximum(out,feasible*z)
    assert out.tolist()==targets
    return sha256(out.tobytes()).hexdigest()


def main():
    path=ROOT/"joint-moment/frontier.py"
    assert sha(path)=="5fb4e9496b5db775cddc4b5f041b374db81f89582ae5cbf4ca9facde8ff9e6c6"
    spec=util.spec_from_file_location("frontier",path)
    f=util.module_from_spec(spec)
    sys.modules["joint"]=j
    spec.loader.exec_module(f)
    keys,groups=j.old.source()
    nodes=np.ascontiguousarray(np.array([[f.verify(*keys[i//4],p) for p in ps] for i,ps in enumerate(groups)],
                                         dtype=np.int64).transpose(1,2,0))
    d,e=[json.loads((HERE/(n+".json")).read_bytes()) for n in ("planes","bridge")]
    assert d["driver"]==sha("planes.py") and e["script"]==sha("bridge.py") and e["first"]==sha("planes.json")
    pairs=[]
    for s,g in d["grids"].items():
        h,r=map(int,s.split("/"))
        y=tuple((i+r)//h for i in range(16))
        caps=[g["cuts"][w]["cap"] for w in ("61","2")]
        pairs.append(verify(y,14,nodes,caps))
    words={tuple(r["y"]) for r in e["grids"]}
    # Exhaust all slopes and offsets for 17, 18 and 19. Dropping any
    # integer multiple of x is already accounted for in the basis.
    cases=0
    for h in (2,4,8):
        for a in range(h):
            for b in range(h):
                y=tuple((a*i+b)//h for i in range(16))
                assert not any(y) or y in words or tuple(i-x for i,x in enumerate(y)) in words
                cases+=1
    assert cases==84
    for r in e["grids"]:
        pairs.append(verify(tuple(r["y"]),13,nodes,[r["caps"][w] for w in ("61","2")]))
    data={"driver":sha("check.py"),"base":sha(path),"result":sha("bridge.json"),"orientations":cases,
          "hashes":pairs,"groups":len(pairs)*2*1440}
    save("check.json",data)
    print(cases,len(pairs),data["groups"])


if __name__=="__main__":
    main()
