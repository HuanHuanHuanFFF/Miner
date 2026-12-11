"""Derive the two-word cells, enumerate every natural terminal state and seal the low tags."""
from collections import Counter
from datetime import datetime
from hashlib import sha256
import gzip
import json
from math import factorial
import os
from pathlib import Path
import struct

for name in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS"):
    os.environ[name]="1"
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
M,N,S=1<<23,1<<14,1<<17
HALF=N//2
START=0x3f800000
SIGN=1<<31
CUT=0x317218
OFF=[(-CUT)%N,CUT%N]
Q=1<<192


def stamp():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def sha(b):
    return sha256(b).hexdigest()


def dump(n,x):
    (HERE/n).write_bytes((json.dumps(x,indent=2)+"\n").encode())


def raw(sign,z):
    return (START+z) if not sign else (START+SIGN+M-1-z)


def true_bounds(sign,z):
    # Allows synthetic centers outside |x| in [1,2) by continuing the exact x-axis.
    x=M+(M-1-z if sign else z)
    assert 0<x<=4*M and 2*Q<factorial(57)
    y=t=Q
    for k in range(1,57):
        t=t*x//(4*M*k)
        y+=t
    u=y+113
    for _ in range(2):
        y,u=y*y//Q,-(-u*u//Q)
    if sign:
        y,u=Q*Q//u,-(-Q*Q//y)
    e=y.bit_length()-193
    assert e==u.bit_length()-193
    fac=1<<(23-e)
    o=(126+e)*M
    return y*fac+o*Q,u*fac+o*Q,e


def rne(sign,z):
    a,b,_=true_bounds(sign,z)
    y=(a+Q//2)//Q
    assert y==(b+Q//2)//Q
    return y


def sample(sign,row):
    z0=row*N-OFF[sign]
    beg,end=max(0,z0),min(M,z0+N)
    cm=z0+HALF
    y,v,e=true_bounds(sign,cm)
    assert e==true_bounds(sign,beg)[-1]==true_bounds(sign,end-1)[-1]
    H=y//Q
    F=(S*(y%Q)+Q//2)//Q
    assert H==v//Q and F==(S*(v%Q)+Q//2)//Q
    A=S+((H+32)%M>>6)
    B=F+73728
    eps=(((H+32)&63)-32)*S+F
    assert H%M<M-32 and abs(eps)<=M//2
    t=np.arange(beg-cm,end-cm,dtype=np.int64)
    step=A*t
    prod=(step>>14)*t
    p=B+step+(prod>>10)
    cold=(p&0x1c000)==0
    assert np.max(abs(step))<SIGN and np.max(abs(p))<SIGN
    assert np.max(abs(prod))<SIGN
    count=int(cold.sum())
    tc=t[cold]
    s=step[cold]
    l=(((eps>>5)*tc+(1<<17))>>18)
    q=(s*tc)>>24
    quad=(l*tc+(1<<23))>>24
    cube=((((q>>3)*tc)>>14)*21845+(1<<21))>>22
    cold_p=B-8192+s+l+q+quad+cube
    assert np.max(abs(cold_p))+8<SIGN
    out=H+(p>>17)
    out[cold]=H+(cold_p>>17)
    undecided=((cold_p+8)&(S-1))<16
    constraints=[]
    for u,c in zip(tc[undecided],cold_p[undecided],strict=True):
        z=int(u)+cm
        y0=H+((int(c)+8)>>17)
        y1=H+((int(c)-8)>>17)
        y=rne(sign,z)
        assert y0-y1==1 and y in (y0,y1)
        constraints.append((raw(sign,z),int(c),y,y0-y))
    return H,B,A,count,constraints,int(np.max(abs(p))),out


def seal(pairs):
    # 14 input bits, work only on the exactly enumerated unresolved set.
    # Scan one predetermined permutation of the finite field, no tuning on development data.
    for i in range(N):
        tag=(i*10037)%N
        if all(((w*tag>>13)&1)==bit for w,p,y,bit in pairs):
            return tag,i+1
    return None,None


def main():
    start=stamp()
    table=[]
    constraints=[]
    misses=[]
    stats=[]
    for sign in (0,1):
        cold=wrong0=wrong8=0
        m=Counter()
        peak=attempts=0
        for row in range(513):
            H,B,A,n,keys,p,out=sample(sign,row)
            seed,count=seal(keys)
            if seed is None:
                misses.append([sign,row,keys])
                seed=count=0
            attempts=max(attempts,count)
            peak=max(peak,p)
            cold+=n
            m[len(keys)]+=1
            wrong0+=sum(H+(p0>>17)!=y for w,p0,y,b in keys)
            wrong8+=sum(b for w,p0,y,b in keys)
            constraints.extend([sign,row,*k] for k in keys)
            table.append((H,B*N+seed))
        stats.append({"sign":sign,"hot":M-cold,"cold":cold,"keys_per_row":m,
                      "max_abs_hot_p":peak,"max_seed_trials":attempts,
                      "errors_plain_cold":wrong0,"errors_fixed_plus8":wrong8})
    body=b"".join(struct.pack("<II",*r) for r in table)
    flow=gzip.compress(b"".join((json.dumps(k)+"\n").encode() for k in constraints),mtime=0)
    (HERE/"cells.bin").write_bytes(body)
    (HERE/"obligations.jsonl.gz").write_bytes(flow)
    doc={"start":start,"finish":stamp(),"driver_sha256":sha(Path(__file__).read_bytes()),
         "plan_sha256":sha((HERE/"PLAN.md").read_bytes()),"table_sha256":sha(body),
         "records_sha256":sha(flow),"constraints":len(constraints),"misses":misses,
         "columns":["sign","row","raw_input","unperturbed_p","true_RNE","expected_bit"],
         "phase_offsets":OFF,"stats":stats}
    dump("design.json",doc)
    print(start,stamp(),stats,len(constraints),"unsolved",len(misses),misses[:2])


if __name__=="__main__":
    main()
