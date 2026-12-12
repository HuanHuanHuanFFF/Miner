"""Independent direct negative exponent intervals, polynomial error interpolation and cut replay."""
from decimal import Decimal, localcontext
from fractions import Fraction as F
import gzip
import json
import os
from pathlib import Path
import struct
for key in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS"):
    os.environ[key]="1"
import numpy as np
from design import HERE,HI,LO,K,N,S,M,sha,dump,stamp

Q=1<<30


def rank(z):
    w=HI-z
    e=w//M-383
    x=Decimal(M+w%M)/Decimal(1<<(23-e))
    y=(-x).exp()
    a,b=F(y.next_minus()),F(y.next_plus())
    E=a.numerator.bit_length()-a.denominator.bit_length()
    if a<F(2)**E:E-=1
    assert b<F(2)**(E+1)
    offset=32*((126+E)*M-K)
    return offset+a*(1<<(28-E)),offset+b*(1<<(28-E)),e,E


def cells():
    table=list(struct.iter_unpack("<II",(HERE/"bank.bin").read_bytes()))
    ranks=list(v for v, in struct.iter_unpack("<q",gzip.decompress((HERE/"rank.q30.gz").read_bytes())))
    seams=[]
    peak=0
    for i,(b,d) in enumerate(table):
        z=i*N
        points=[rank(z+k*512) for k in range(16)]+[rank(z+N-1)]
        for k,(a,h,_,_) in enumerate(points[:-1]):
            assert int(a*Q)==int(h*Q)==ranks[i*16+k]
        if not (b or d):
            assert points[0][3]+1==points[-1][3]
            seams.append(i)
            continue
        e,E=points[0][2:]
        assert points[-1][2:]==(e,E)
        _,K0=e,32*((126+E)*M-K)
        x=b%1024
        gain=(b+x*z+S)%(2*S)-S
        assert gain+x*(N-1)<S
        def value(j):
            return d+F((z%M+j)*(gain+j*x),M)
        adj=2*S*round((points[0][0]+18-value(0))/(2*S))
        worst=F(0)
        for k,(l,r,_,_) in enumerate(points):
            v=value(min(k*512,N-1))+adj-18
            worst=max(worst,abs(l-v),abs(r-v))
        curvature=max(abs((v-K0)*F(2)**(2*e-46)-F(2*x,M))
                      for v in (points[0][0],points[-1][1]))
        err=worst+curvature*512**2/8
        assert err<2 and points[0][0]>0 and points[-1][1]<2*S-20
        peak=max(peak,float(err))
    return ranks,seams,peak,table


def proof(ranks,seams):
    cuts=list(struct.iter_unpack("<II",gzip.decompress((HERE/"cuts.u32le.gz").read_bytes())))
    prior=-1
    counts=[0]*4
    for a,b in cuts:
        assert prior<a<b<len(ranks) and not ((b-a)%2)
        assert a//16384==b//16384
        assert not any(a//16<=j<=b//16 for j in seams)
        # No initialization from a guessed curvature. For each interval begin
        # with all 8192 residues and use nearest distance to the target circle.
        allowed=np.arange(8192,dtype=np.int64)
        for k in range(1,(b-a)//2+1):
            d=16*(ranks[a]-2*ranks[a+k]+ranks[a+2*k])
            shift=((allowed*k*k)%8192)*Q
            r=(shift-d)%(8192*Q)
            allowed=allowed[np.minimum(r,8192*Q-r)<=128*Q+32]
        assert len(allowed)==0
        counts[a//16384]+=1
        prior=b
    return counts


def main():
    start=stamp()
    info=json.loads((HERE/"measure.json").read_bytes())
    assert all(sha((HERE/p).read_bytes())==h for p,h in info["files"].items())
    with localcontext() as c:
        c.prec=64
        ranks,seams,peak,table=cells()
    checks=proof(ranks,seams)
    cap=json.loads((HERE/"capacity.json").read_bytes())
    assert checks==cap["cuts_by_e_2_1_0_minus1"]
    assert seams==[i for i,_,_ in info["seams"]]
    n=0
    for w,ref,candidate,_,_ in struct.iter_unpack("<5I",gzip.decompress((HERE/"trace.u32le.gz").read_bytes())):
        if not LO<=w<=HI:
            assert candidate==0
            continue
        z=HI-w
        b,d=table[z//N]
        L=(b+b%1024*z+S)%(2*S)-S
        p=(d+(z%M)*L//M)%(2*S)
        assert candidate==(K+p//32 if p%32>=4 else 1)
        assert candidate==1 or candidate==ref
        n+=1
    out={"start":start,"finish":stamp(),"driver":sha(Path(__file__).read_bytes()),"inside_grid":n,
         "q30_nodes":len(ranks),"veto_intervals":checks,"independent_error_peak":peak,
         "seams":seams,"inputs":{p:sha((HERE/p).read_bytes()) for p in
            ("measure.json","rank.q30.gz","cuts.u32le.gz","capacity.json","price.json")}}
    print(start,stamp(),n,peak,checks)
    dump("audit.json",out)


if __name__=="__main__":
    main()
