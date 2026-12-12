"""Eliminate an unknown fractional shift by the geometry of a second integer coordinate."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
from math import gcd
from importlib import util
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
H=1<<14
PINS={"joint-moment/joint.py":"cd02a0fe092d7f328753c4e6cd71efdd77a0df6f17fb1f417fdaf61e88cd7b60",
      "winding-rank/SHA256SUMS":"7a3df5f19aa0814c68f81212289007ec04aa0cfc89403a1b73bf97ba701cff1e"}


def sha(p):
    return sha256((HERE/p).read_bytes()).hexdigest()


for name,digest in PINS.items():
    assert sha(ROOT/name)==digest
for line in (ROOT/"winding-rank/SHA256SUMS").read_text().splitlines():
    z,n=line.split(maxsplit=1)
    assert sha(ROOT/"winding-rank"/n)==z
spec=util.spec_from_file_location("joint",ROOT/"joint-moment/joint.py")
j=util.module_from_spec(spec)
spec.loader.exec_module(j)
np=j.np


def save(n,d):
    raw=(json.dumps(d,separators=(",",":"))+"\n").encode()
    if "--emit" in sys.argv:
        (HERE/n).write_bytes(raw)
    else:
        assert (HERE/n).read_bytes()==raw,n


def billing():
    sys.path.insert(0,str(ROOT/"winding-rank"))
    try:
        import tied
        return tied.prices(json.loads((ROOT/"winding-rank/front.json").read_bytes()))[1]
    finally:
        sys.path.pop(0)


def normalize(d):
    k=sorted((i,c) for i,c in d.items() if c)
    if not k:
        return ()
    common=gcd(*(c for i,c in k))*(1 if k[0][1]>0 else -1)
    return tuple((i,c//common) for i,c in k)


def triples(y):
    # Divide the leading moments of parallel line triples out of a
    # difference of curvatures. Includes non-uniform abscissae.
    groups=defaultdict(list)
    for x,z,t in combinations(range(16),3):
        if (y[z]-y[x])*(t-x)!=(y[t]-y[x])*(z-x):
            continue
        g=gcd(t-x,y[t]-y[x])
        k=normalize({x:t-z,z:x-t,t:z-x})
        den=sum(i*i*c for i,c in k)
        assert den>0
        groups[(t-x)//g,(y[t]-y[x])//g].append((k,den))
    for vs in groups.values():
        for (u,a),(v,b) in combinations(vs,2):
            r=defaultdict(int)
            for i,c in u:
                r[i]+=c*b
            for i,c in v:
                r[i]-=c*a
            k=normalize(r)
            if k:
                yield k


def planes(y):
    # Moment of each bivariate monomial: if a common 2-adic factor
    # survives in every moment the represented sum must also contain it.
    src={k for k,t in j.kernels()}
    src.update(triples(y))
    out=[]
    for k in sorted(src):
        n=sum(c for i,c in k if c>0)
        if n>537:
            continue
        assert sum(c for i,c in k)==sum(i*c for i,c in k)==0
        m=gcd(H,sum(c*i*i for i,c in k),sum(c*y[i] for i,c in k),
              sum(c*y[i]**2 for i,c in k),sum(c*i*y[i] for i,c in k))
        if m>4*n:
            out.append((k,n,m))
    return out


def build():
    keys,groups=j.old.source()
    data=np.ascontiguousarray(np.array([[j.node(*keys[i//4],p) for p in ps]
                           for i,ps in enumerate(groups)],dtype=np.int64).transpose(1,2,0))
    assert data.min()>-(1<<48) and data.max()<1<<48
    result={}
    for h in (2,4):
        for r in range(h):
            y=tuple((x+r)//h for x in range(16))
            cand=[]
            weights=planes(y)
            for k,n,m in weights:
                lo,hi=j.intervals(data,k)
                cand.append(("plane",k,sum(1<<i for i,c in k),{"plane":m},n,lo,hi))
            cuts=j.cuts(cand,"plane")
            result[f"{h}/{r}"]={"rows":len(cand),"weights":sha256(repr(weights).encode()).hexdigest(),"cuts":cuts}
            print(h,r,len(cand),[(sum(t["veto"]),sum(16-n for n in t["cap"])) for t in cuts.values()],flush=True)
    return keys,result


def costs(keys,result):
    charge=billing()
    anchor=json.loads((ROOT/"winding-rank/congruence.json").read_bytes())["tests"]["8192"]["caps"]
    strict=json.loads((ROOT/"winding-rank/tied.json").read_bytes())["tests"]["2/8192"]["caps"]
    totals={}
    for W in (61,2):
        cap=[max(q["cuts"][W]["cap"][i] for q in result.values()) for i in range(1440)]
        combined={}
        for cross in (False,True):
            counts={}
            for i,key in enumerate(keys):
                loss=(64-sum(cap[4*i:4*i+4]))*H
                if cross:
                    high=sum(a[0] for a in anchor[i]) if W==61 else sum(strict[i])
                    loss=min(loss,(1<<20)-high)
                counts[tuple(key)]=loss
            price=charge(counts)
            total=sum(x*(1+(g==4)) for (g,w),x in counts.items())
            combined["any_shift" if cross else "up_to_18"]={"losses":list(counts.values()),"loss":total,"ratio":price}
            print(W,cross,total,price["8K"][6],flush=True)
        totals[W]={"cap":cap,**combined}
    return totals


def main():
    keys,result=build()
    totals=costs(keys,result)
    save("planes.json",{"driver":sha("planes.py"),"plan":sha("PLAN.md"),"pins":PINS,
        "coordinates":keys,"grids":result,"summary":totals})


if __name__=="__main__":
    main()
