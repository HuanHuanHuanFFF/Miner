"""The four suffix quarters must move together, even with a nonlinear low-word prefix."""
from math import prod
from fractions import Fraction as F
import json
from planes import HERE,ROOT,j,np,save,sha,billing
from allocation import cross,placement

N,S,M=1<<20,1<<31,1<<23


def motion(tab,h):
    # z = 4x+i, i=0..3; one common floor((a z+b)/(4h)).
    # Original step 2^14, so the discarded bottom bits coincide.
    def ident(y):
        if not any(y):
            return tuple(t//2 for t in range(16))
        if y in tab:
            return y
        return tuple(t-u for t,u in enumerate(y))
    seen=set()
    for a in range(4*h):
        for b in range(4*h):
            choices=[]
            for i in range(4):
                slope=a%h
                bias=(b+i*a)//4%h
                y=tuple((slope*t+bias)//h for t in range(16))
                token=ident(y)
                assert token in tab
                # Recompute the 64 phases in raw order, allowing a
                # constant, integer tilt and reflection. No floating fit.
                full=[(a*(4*x+i)+b)//(4*h) for x in range(16)]
                def linear(sign):
                    v=[u-sign*t for u,t in zip(full,token)]
                    return all(u==v[0]+k*(v[1]-v[0]) for k,u in enumerate(v))
                assert linear(1) or linear(-1) or linear(0)
                choices.append(token)
            seen.add(tuple(choices))
    upper=np.zeros(360,dtype=np.int32)
    chosen=[]
    for c in sorted(seen):
        size=sum(np.array(tab[y][k::4]) for k,y in enumerate(c))
        upper=np.maximum(upper,size)
        chosen.append(size.tolist())
    # Second accumulation by row rather than reducing over choices first.
    assert list(map(max,zip(*chosen)))==upper.tolist()
    return len(seen),[(64-t)<<14 for t in upper.tolist()]


def oriented(data,d,mode):
    # For h=4 the reflected direction is not necessarily a stored y;
    # motion() chooses an actual grid, not a lexicographic convention.
    tab={tuple((x+int(key[-1]))//int(key[0]) for x in range(16)):r["cuts"][mode]["cap"]
         for key,r in data["grids"].items() if key!="2/1"}
    ext={tuple(r["y"]):r["caps"][mode] for r in d["grids"]}
    short,first=motion(tab,4)
    high,second=motion(ext,8)
    pair=[]
    for x,y,(a,b,c,old) in zip(first,second,d["results"][mode]["counts"],strict=True):
        k=min(max(a,x),max(b,y),c)
        assert k>=old
        pair.append([x,y,k])
    return [short,high],pair


def charge(loss,archive):
    prev=json.loads((HERE/"allocation.json").read_bytes())
    src,_,pins=archive
    assert prev["dev"]==pins
    doc=json.loads((ROOT/"winding-rank/front.json").read_bytes())
    lanes=[]
    for name,base,fee,live,old in prev["lanes"]:
        a,fn=name.split("-")
        f=("exp","sigmoid","tanh").index(fn)
        hist=doc["targets"][name]["paths"]
        overhead=int(next(iter(hist["miss"])))-int(next(iter(hist["hit"])))+1
        lane=src[a,fn]
        extra=[0,0,0]
        for s in (0,1):
            for j0 in range(72):
                idx=min(4,2*f+s)*72+j0
                if not loss[idx]:
                    continue
                start=s*S+122*M+j0*N
                fees=[lane[w][0]+overhead for w in sorted(lane) if start<=w<start+N]
                inc=placement(f,start,loss[idx],fees)
                extra=[a+b for a,b in zip(extra,inc)]
        assert all(x>=y for x,y in zip(extra,old))
        lanes.append([name,base,fee,live,extra])
    out={}
    for n in (4,5,6):
        x=F(73728**2,(65536+18960)*(65536+20500))**30
        for lane in lanes:
            for a,b,h,m,k in zip(*lane[1:],(11,6,1)):
                x*=F(b+n*h+m,a)**k
        out[n]=[float(x)**(1/120),x>F(9,10)**120]
    return lanes,out


def main():
    data,d,check=[json.loads((HERE/(s+".json")).read_bytes()) for s in ("planes","bridge","check")]
    assert d["first"]==sha("planes.json") and check["result"]==sha("bridge.json")
    archive=cross()
    price=billing()
    results={}
    for W in ("61","2"):
        n,items=oriented(data,d,W)
        loss=[t[2] for t in items]
        by={tuple(k):z for k,z in zip(data["coordinates"],loss)}
        ratios=price(by)
        total=sum(z*(1+(g==4)) for (g,w),z in by.items())
        results[W]={"transitions":n,"columns":"<=18 raw, 19 raw, min with large and tied",
                    "caps_loss":items,"loss":total,"ratios":ratios}
        if W=="61":
            lanes,fees=charge(loss,archive)
            results[W].update(lanes=lanes,fees=fees)
            assert fees[5][1]
            print("Q60",fees)
        print(W,n,total,ratios["8K"][5],ratios["front"][6])
    save("couple.json",{"driver":sha("couple.py"),"allocation":sha("allocation.json"),
                        "audit":sha("check.json"),"summary":results})


if __name__=="__main__":
    main()
