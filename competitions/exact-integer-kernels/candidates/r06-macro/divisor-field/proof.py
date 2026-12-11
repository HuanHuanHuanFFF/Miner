"""Directed integer and fraction audit, independent of the host exp oracle."""
from collections import Counter
from fractions import Fraction as F
from math import factorial
import gzip
import json
from pathlib import Path
import struct
from run import HERE, C, D, LO, HI, S, M, anchors, time, sha, dump

U=1<<192


def up(num,den):
    return -(-num//den)


def series(x):
    assert 0<=x<=U and 2*U<factorial(57)
    a=t=U
    for i in range(1,57):
        t=t*x//(U*i)
        a+=t
    return a,a+113


def constants():
    a=sum(F(2,(2*i+1)*3**(2*i+1)) for i in range(78))
    b=a+F(9,4*157*3**157)
    assert 0<C-b*2**32<C-a*2**32<F(181,1000)
    for i,y in enumerate(anchors()):
        x=F(2*i+1,1024)
        p,_=series(int(U*a*x))
        _,q=series(int(U*b*x)+1)
        assert (2*y-1)*U<2*S*p<=2*S*q<(2*y+1)*U
        assert S<y<(1<<32)-1024
    return {"ln2_terms":78,"verified_anchors":512}


def quotient():
    # Walk quotient-change events, not X-high cells. This separately counts
    # every binary32 word in either slot and the largest signed residual.
    totals=Counter()
    maximum=Counter()
    for e in range(-5,4):
        stride=1<<(e+5)
        x=M*stride
        end=2*x
        while x<end:
            q=x//D
            quotients={a:(x//65536*a)//262144 for a in (47274,47275)}
            next_events=[end,up((q+1)*D,stride)*stride]
            next_events.extend(65536*up((v+1)*262144,a) for a,v in quotients.items())
            y=min(next_events)
            assert x<y<=end and y%stride==0
            assert q==((x//stride)<<8)//(D<<(3-e))==(y-stride)//D
            f,n=quotients[47274],quotients[47275]
            assert q-f in (0,1) and abs(q-n)<=1 and max(q,n)<=11820
            m=(y-x)//stride
            totals["positive"]+=m
            totals["adjacent"]+=m*(n!=q)
            totals["octave"]+=m*((n>>9)!=(q>>9))
            totals["corrected"]+=m*(q!=f)
            for z,t in ((q,"fixed"),(n,"near")):
                maximum[t]=max(maximum[t],abs(8192*x-C*(2*z+1)//2),
                               abs(8192*(y-stride)-C*(2*z+1)//2))
            x=y
    return dict(totals),dict(maximum)


def error(max_r0):
    # Q31 on the current anchor grid. Delta is the exact real residual.
    E0=F(11821*181,1000)
    T=F(max_r0+E0,1<<41)
    R=(max_r0+512)//1024
    assert max_r0+512<S and R<=2002128 and T<F(1,1000)
    V=up(R,32)
    assert V**2+(1<<21)<1<<32
    Z=R+((V**2+(1<<21))>>22)
    assert Z<1<<21
    G=1<<21
    assert G*2047<2*S and G*up(Z,2048)+256<S
    # Rounds of signed R, rounded v^2, floor v=r/32, Taylor tail.
    er=E0/1024+F(1,2)
    ez=er*(1+T)+er**2/(2*S)+F(1,2)+F(62*(R+31),S*2)+T**3*S/(6*(1-T))
    eg=F(1,2**21)+F(1,2*S)
    et=1+2*ez+eg*Z
    assert et<9
    # A+d+118 fits between 0 and 2^32+2^31; if wrapped, p < 0x80000080.
    assert 2*Z+118+1<S
    return {"max_abs_delta":float(T),"max_r":R,"max_v":V,"max_z":Z,
            "linear_error":float(er),"expm1_error":float(ez),
            "tick_limit_exact":str(et),"tick_limit":float(et),"applied_guard":10}


def value(w):
    return (M+w%M)<<(192+w//M-150)


def verify_seams(doc):
    seen,good=0,0
    for w,y,f,n in struct.iter_unpack("<IIII",gzip.decompress((HERE/"host.u32le.gz").read_bytes())):
        a=w&(S-1)
        if not LO<=a<HI:
            continue
        x=value(a)>>(192-28)
        q=x//D
        k=((x>>16)*47275)>>18
        if q>>9==k>>9:
            continue
        l,h=series(value(a)//16)
        for _ in range(4):
            l,h=l*l//U,up(h*h,U)
        if w&S:
            l,h=U*U//h,up(U*U,l)
        assert value(y-1)+value(y)<2*l<=2*h<value(y+1)+value(y)
        seen+=1
        good+=n==y
    assert (seen,good)==(doc["counts"]["octave"],doc["counts"]["octave_near_accept"])
    return {"checked":seen,"nearby_returned":good}


def main():
    start=time()
    src=(HERE/"host.json").read_bytes()
    doc=json.loads(src)
    assert all(sha((HERE/p).read_bytes())==v for p,v in doc["files"].items())
    const=constants()
    counts,bounds=quotient()
    n=doc["population"]["positive_magnitudes"]
    assert counts==dict(positive=n["total"],adjacent=n["different_slot"],
                        octave=n["different_octave"],corrected=n["one_correct"])
    assert bounds==doc["population"]["largest_absolute_r0"]
    eps=error(max(bounds.values()))
    seams=verify_seams(doc)
    out={"start":start,"finish":time(),"script":sha(Path(__file__).read_bytes()),
         "host":sha(src),**const,"counts":counts,"bounds":bounds,"error":eps,"seams":seams}
    print(out)
    dump("proof.json",out)


if __name__=="__main__":
    main()
