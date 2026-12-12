"""Independent rational endpoints, triple exclusion and all 65536 incidence sets."""
from fractions import Fraction as F
from contextlib import contextmanager
import ctypes as ct
import gzip
import json
from math import factorial
import os
from pathlib import Path
import subprocess as sp
from tempfile import TemporaryDirectory

from screen import HERE,M,U,K,S,N,L,STEP,TRIPLES,helper,sha,digest,save,FN


@contextmanager
def exact(h):
    import _ctypes
    assert all(sha(h.KIT/n)==v for n,v in h.REF.items())
    with TemporaryDirectory(dir=HERE) as tmp:
        p=Path(tmp)
        lib=p/("ref.dll" if os.name=="nt" else "ref.so")
        sp.run(["gcc",*h.FLAGS,"-include",str(h.KIT/"eik.h"),str(h.KIT/"template.c"),"-o",str(lib)],
               cwd=p,check=True,timeout=32,env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),tmp))
        dll=ct.CDLL(str(lib))
        try:
            calls=[getattr(dll,"eik_"+f) for f in FN]
            for f in calls:
                f.restype=ct.c_uint32
                f.argtypes=[ct.c_uint32]
            yield calls
        finally:
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(dll._handle)


def verify_y(g,w):
    # 32/256 <= 1/8, exp from an integer series, eight outward squares.
    X=F((M+w%M)*(1+(g==4)),1<<(150-(w>>23)))
    P=1<<184
    assert 0<X<32 and 2*P<8**45*factorial(45)
    c=a=P
    for j in range(1,45):
        c=c*X.numerator//(X.denominator*256*j)
        a+=c
    b=a+89
    for _ in range(8):
        a,b=a*a//P,-(-b*b//P)
    output=[]
    for z in (a,b):
        y=[F(z,P),F(P,z),F(z,z+P),F(P,z+P),F(z-P,z+P)][g]
        e=y.numerator.bit_length()-y.denominator.bit_length()
        e-=int(y<F(2)**e)
        rank=(126+e)*M+y*F(2)**(23-e)
        output.append((e,int(rank*32*K),round(rank)))
    assert output[0]==output[1]
    return output[0]


def run():
    s=json.loads((HERE/"screen.json").read_bytes())
    assert s["driver"]==sha("screen.py") and s["plan"]==sha("PLAN.md")
    assert sha("determinants.jsonl.gz")==s["proofs"]
    raw=gzip.decompress((HERE/"determinants.jsonl.gz").read_bytes())
    assert digest(raw)==s["plain"]
    families=list(map(json.loads,raw.splitlines()))
    assert [(g,w) for g,w,*_ in families]==[(g,122*M+j*N) for g in range(5) for j in range(72)]
    allbits=(1<<65536)-1
    has=[(allbits//((1<<(1<<j))+1))<<(1<<j) for j in range(16)]
    bad=[has[x]&has[y]&has[z] for x,y,z,*_ in TRIPLES]
    larger=[sum(1<<j for j in range(65536) if j.bit_count()==i) for i in range(17)]
    for j in range(15,-1,-1):
        larger[j]|=larger[j+1]
    totals=[0,0]
    checks=[0,0]
    refs=0
    caps=[]
    h=helper().helper("fused-coordinate/test.py")
    with exact(h) as oracle:
        for g,w,ps,windows in families:
            sums=[0,0]
            for j,sec in enumerate(windows):
                nodes=[]
                for i,parts in enumerate(ps):
                    lo=w+L*i+j*STEP
                    a,b,err=parts[j]
                    ea,u,r0=verify_y(g,lo)
                    eb,v,r1=verify_y(g,lo+STEP-1)
                    assert a==u and b==v and ((ea!=eb)==(err is None))
                    for q,y in ((lo,r0),(lo+STEP-1,r1)):
                        assert oracle[g//2](q+S*(g%2))==y
                        refs+=1
                    if err is not None:
                        factor=(4 if g==4 else 2)*M*(STEP-1)**2*4*K
                        assert (err-1)*(1<<(2*(150-w//M)))>=factor
                    nodes.append((a,b,err))
                for k,span in enumerate((61,2)):
                    chosen=sec["allowed"][k]
                    size=chosen.bit_count()
                    sums[k]+=(16-size)*STEP
                    bigger=0 if size==16 else larger[size+1]
                    mask=int(sec["masks"][k],16)
                    while mask:
                        m=mask&-mask
                        mask-=m
                        t=m.bit_length()-1
                        x,y,z,l,r,n=TRIPLES[t]
                        assert l+r==n and (y-x)*l==(z-y)*r
                        co=(l,-n,r)
                        u,v,e=zip(*(nodes[i] for i in (x,y,z)))
                        q0,q1=[sum(b*c for b,c in zip(a,co)) for a in (u,v)]
                        bound=sum(b*abs(c) for b,c in zip(e,co))
                        low,high=min(q0,q1)-bound,max(q0,q1)+bound
                        def impossible(period,allowance):
                            return (low-allowance*n*K-1)//(period*K)==(high+allowance*n*K)//(period*K)
                        # If the residue interval has a multiple of P, it has a
                        # multiple of P/2. Prove the smaller-period branch by range.
                        p=2
                        while p<=U and not impossible(p,span+1):
                            p*=2
                        assert p==2 or impossible(U,span+p//2-1)
                        assert not all(chosen>>j&1 for j in (x,y,z))
                        bigger&=~bad[t]
                        checks[k]+=1
                    assert not bigger
            caps.append([g,w,*sums])
            for k,x in enumerate(sums):
                totals[k]+=x*(1+(g==4))
    assert caps==s["caps"] and totals==s["minimum_misses"]
    return {"driver":sha("audit.py"),"parent":sha("screen.json"),"reference":h.REF,"exact_calls":refs,
            "verified_edges":checks,"all_sets":65536,"minima":totals}


if __name__=="__main__":
    d=run()
    save("audit.json",d)
    print(d)
