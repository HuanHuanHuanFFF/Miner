"""Certified sign data and a min-width two-potential lift on natural words."""
import gzip
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import struct
import time

import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
E=HERE.parent/"embedded-step"
START=0xbf800000
Q=1<<96


def sha(x):
    return sha256(x).hexdigest()


def dump(path,obj):
    (HERE/path).write_bytes((json.dumps(obj,indent=2)+"\n").encode("ascii"))


def table():
    raw=(E/"bank.bin").read_bytes()
    assert sha(raw)=="0366dbd5a0ab73f2fce7fb79464493323b3d7c04be3aebf18c787b19352c3ae3"
    return list(struct.iter_unpack("<II",raw))


def base(i):
    return START+(i<<16) if i<128 else 0xc0000000+((i-128)<<15)


def floor96(z):
    s=t=F(1)
    for n in range(1,49):
        t*=(-z)/n
        s+=t
    assert int(Q*(s-t*z/49))==int(Q*s)
    return int(Q*s)


def collect():
    # A row stores the two tightest opposite constraints per t-bin, with
    # witnesses. The whole sweep includes seams and both exponent scales.
    y=floor96(F(1))
    factors=[floor96(F(1,1<<n)) for n in (23,22)]
    err=2*(1<<24)+1
    out=[]
    n_hot=n_low=n_high=n_seam=0
    for i,(H,B) in enumerate(table()):
        e=int(i>=128)
        a=(H&65535)-65536 if H else 0
        c=B%256
        k=factors[e]
        slot=[[ -1,0,2048,0] for _ in range(128)]
        y0=y
        for ix in range(0,65536,1<<e):
            t=ix-32768
            m=a*t
            p=B+m+(((c-(m>>16))*t)>>8)
            w=base(i)+(ix>>e)
            if H:
                b=y.bit_length()-97
                assert (y+err).bit_length()==y.bit_length()
                shift=73+b
                mid=y+(1<<(shift-1))
                assert mid>>shift==(mid+err)>>shift
                truth=((126+b)<<23)+(mid>>shift)
                lo=p&16383
                r=H+(p>>14)-truth
                if lo>=2048:
                    assert r==0
                    n_hot+=1
                else:
                    cell=slot[ix>>9]
                    if r==1:
                        n_low+=1
                        if lo>cell[0]:
                            cell[0]=lo;cell[1]=w
                    else:
                        assert r==0
                        n_high+=1
                        if lo<cell[2]:
                            cell[2]=lo;cell[3]=w
                assert 8192<p<2**32-8192
            else:
                n_seam+=1
            y=(y*k)>>96
        out.append([i,y0,y,slot])
    buf=gzip.compress("".join(json.dumps(r,separators=(",",":"))+"\n" for r in out).encode(),mtime=0)
    (HERE/"bounds.jsonl.gz").write_bytes(buf)
    dump("coverage.json",{"bounds":sha(buf),"hot":n_hot,"lower":n_low,"upper":n_high,"seam":n_seam,
        "q96_factors":factors,"error_units":err,"bank":sha((E/"bank.bin").read_bytes())})
    print("Natural counts",n_hot,n_low,n_high,n_seam)


def bounds():
    buf=(HERE/"bounds.jsonl.gz").read_bytes()
    assert sha(buf)==json.loads((HERE/"coverage.json").read_bytes())["bounds"]
    return np.array([json.loads(r)[3] for r in gzip.decompress(buf).splitlines()],dtype=np.int64)


def solve():
    # For a fixed width W, a lower decision at l requires X_i-Y_j>=l+1-W;
    # upper at h requires X_i-Y_j<=h. Eliminate X to a 128-node graph.
    samples=bounds()
    L,U=samples[:,:,0]+1,samples[:,:,2].copy()
    L[L==0]=-10**7
    U[U==2048]=10**7
    graph=np.full((128,128),10**8,dtype=np.int64)
    arg=np.zeros_like(graph)
    for i in range(len(L)):
        row=U[i,:,None]-L[i,None,:]   # source k to destination j
        arg[row<graph]=i
        np.minimum(graph,row,out=graph)

    def run(w):
        y=np.zeros(128,dtype=np.int64)
        parent=np.zeros_like(y)
        for _ in range(128):
            r=graph+w+y[:,None]
            v=r.min(axis=0)
            changed=np.flatnonzero(v<y)
            if not changed.size:
                return y,None
            parent[changed]=r.argmin(axis=0)[changed]
            y[changed]=v[changed]
        j=int(changed[0])
        for _ in range(128):
            j=int(parent[j])
        loop=[];first=j
        while True:
            k=int(parent[j])
            i=int(arg[k,j])
            loop.append([k,j,i,int(graph[k,j]+w),samples[i,j,:2].tolist(),samples[i,k,2:].tolist()])
            j=k
            if j==first:
                break
        assert sum(a[3] for a in loop)<0
        return None,loop

    a,b=0,2048
    while a+1<b:
        m=(a+b)//2
        if run(m)[1] is not None:
            a=m
        else:
            b=m
    y,_=run(b)
    loop=run(b-1)[1]
    assert y is not None and loop
    lo=(L-b+y).max(axis=1)
    hi=(U+y).min(axis=1)
    assert np.all(lo<=hi)
    x=(lo+hi)//2
    for i,(H,B) in enumerate(table()):
        if not H:
            x[i]=0
    two=x[:,None]-y
    assert np.max(np.abs(two))<4096 and np.all((L-b<=two)&(two<=U))
    assert np.max(np.abs(x))<32768 and np.max(np.abs(y))<32768
    # No private potential: strongest possible cut for every j.
    top=L.max(axis=0)
    bot=U.min(axis=0)
    u=int(max(top-bot))
    single=(top-u+bot)//2
    assert np.max(np.abs(single))<4096
    k=int(np.argmax(top-bot))
    result={"width":b,"row":x.tolist(),"phase":(-y).tolist(),"negative_cycle_width_minus_one":loop,
            "range":[int(two.min()),int(two.max())],"single_width":u,"single":single.tolist(),
            "single_witness":[k,samples[np.argmax(L[:,k]),k,:2].tolist(),samples[np.argmin(U[:,k]),k,2:].tolist()],
            "bounds_sha256":sha((HERE/"bounds.jsonl.gz").read_bytes())}
    dump("cuts.json",result)
    print("minimum widths",u,b,"cycle",loop,"range",result["range"])


if __name__=="__main__":
    import sys
    tic=time.monotonic()
    if sys.argv[1:]!=["reuse"]:
        collect()
    solve()
    print("seconds",round(time.monotonic()-tic,3))
