"""Independent real-value seeds, word decoding and leaf contradiction verifier."""
from collections import Counter
import ctypes as ct
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
import gzip
import json
import os
import struct
import sys
for k in ("MKL_NUM_THREADS","OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"):
    os.environ[k]="1"
import numpy as np
import run

U,W,P=run.U,run.W,run.P
HERE,L,S,M=run.HERE,run.L,run.S,run.M
R=1<<32
PIN={"nested-lattice/host.json":"c507d24dc3bd5011d1a8d0851b2cf4839d6e1a1af3bcb67166809eef344c2ed6",
     "span-ledger/full.json":"3d0ede58268fa73d9cc53a5c47b49871179e5a43e3ca1b431f919cee419c19c1"}


def seed(w,g):
    def expfloor(x):
        with localcontext() as c:
            c.prec=72
            val=(-D(int(x.numerator))/int(x.denominator)).exp()
            y,z=(int(F(v)*(1<<79)) for v in (val.next_minus(),val.next_plus()))
            assert 0<y==z<1<<79
        return y
    dx=F(1+(g==2),1<<(150-w//M))
    q=expfloor(dx*(M+w%M))
    delta=(1<<79)-1-expfloor(dx)
    assert 0<delta+1<1<<60
    return q>>64,q%(1<<64),delta


def decode(dll,bank,g,i):
    w=(0x3d000000,0x3d800000,0x3c800000)[g]+(i if g==2 else 255-i)*L
    out=(U*L)()
    assert not dll.second(g,*seed(w,g),out)
    ans=np.ctypeslib.as_array(out).astype(np.int64)
    fp=run.digest(bytes(out))
    b,d=bank[256*g+i]
    if not (b or d):
        return w,fp,[0,L,0,0],None
    z=np.arange(i*L,(i+1)*L,dtype=np.int64)
    a,q=(b%128,4) if g==2 else (b%512,8)
    assert int(z[-1])*a<R
    l=(b+a*z//q)%R
    if g==2:
        l=(l+S)%R-S
    prod=l*z
    p=(d+prod//(1<<25))%R
    pred=(w+np.arange(L)-p//256 if g==2 else (0x3f000000,0x3e800000)[g]+p//256)
    change=ans-pred if g==2 else pred-ans[::-1]
    guard=p%256<(32 if g==2 else 16)
    assert np.all(change[~guard]==0)
    turn=change[guard]
    assert np.all((turn==0)|(turn==1))
    n,k=len(turn),int(turn.sum())
    return w,fp,[L-n,0,n-k,k],(z[guard],turn,prod[guard],p[guard])


def unpack(tape,stats,labels,variant,m):
    xs,t,prod,_=labels
    h=m//2
    def allow(i,a,end):
        # Lift the i-th permitted arc relative to input 0 onto the
        # real line, sweep a slope interval, then clip all translates.
        diff=int(xs[i]-xs[0])
        origin=h*int(t[i]-t[0])-variant*int(prod[i]-prod[0])
        left=origin-end*diff
        right=origin-a*diff+h-1
        return [(max(0,left+k*m),min(h-1,right+k*m))
                for k in range(-((right-0)//m),(h-1-left)//m+1)]
    nxt,hash64=0,0
    used=set()
    for _ in range(stats[5]):
        a,width,u,v=next(tape)
        assert a==nxt and 0<width<=m-a and width&-width==width and not a%width
        nxt=a+width
        assert max(u,v)<len(xs)
        used.update((0,u,v))
        for l1,h1 in allow(u,a,nxt-1):
            for l2,h2 in allow(v,a,nxt-1):
                assert max(l1,l2)>min(h1,h2)
        hash64=(hash64*0x9e3779b97f4a7c15+65536*u+v)%(1<<64)
    assert hash64==stats[4] and nxt==stats[3]==m
    return len(used)


def run_all():
    assert all(run.sha(run.ROOT/n)==v for n,v in PIN.items())
    h=json.loads((HERE/"result.json").read_bytes())
    assert h["driver"]==run.sha("run.py") and h["parents"]==run.PINS
    assert all(run.sha(n)==v for n,v in h["files"].items())
    assert h["samples"]==run.sha("samples.u32le.gz")
    tape=struct.iter_unpack("<4I",gzip.decompress((HERE/"samples.u32le.gz").read_bytes()))
    bank=list(struct.iter_unpack("<II",(run.SRC/"carry/bank.bin").read_bytes()))
    ref=json.loads((run.SRC/"carry/host.json").read_bytes())
    prior={r["w"]:r["hashes"] for r in json.loads((run.ROOT/"nested-lattice/host.json").read_bytes())["layers"]}
    exp={r[0]%S:r[-1] for r in json.loads((run.ROOT/"telescoping-axis/host.json").read_bytes())["groups"]}
    tan={r[0]:r[-1] for r in json.loads((run.ROOT/"span-ledger/full.json").read_bytes())["rows"]["tanh"]}
    used,matched=[],Counter()
    total=leaves=labelled=0
    prior_sums=[]
    with run.native((HERE/"replay.c").read_bytes()) as (dll,info):
        dll.second.argtypes=[U,U,W,W,P]
        dll.second.restype=U
        for g in range(3):
            live=0
            stats=[0]*4
            m=1<<(30+(g==2))
            for i in range(256):
                doc=h["rows"][g*256+i]
                assert [doc["chart"],doc["i"]]==[g,i]
                w,fp,c,labels=decode(dll,bank,g,i)
                assert fp==doc["truth"] and c==doc["counts"]
                assert c[0]==ref["hits_per_stratum"][run.FN[g]][i if g==2 else 255-i]
                stats=[x+y for x,y in zip(stats,c)]
                if g==0:
                    assert fp==exp[w]
                    matched["axis"]+=1
                if g==2 and w in tan:
                    assert fp==tan[w]
                    matched["activation"]+=1
                if w in prior:
                    assert fp==prior[w][(1,3,4)[g]]
                    matched["lattice"+str(g)]+=1
                if labels is None:
                    assert not doc["solve"]
                    continue
                live+=1
                n=sum(c[2:])
                labelled+=n
                assert 0<n<65536 and len(doc["solve"])==2
                for mode,s in enumerate(doc["solve"]):
                    assert s[0]==0 and s[1]==2*s[5]-1 and s[3]==m and s[6:]==[0,0]
                    trial,raw=run.search(dll,g,collect(labels,mode,m),n,mode,s[5])
                    assert trial==s
                    witness=unpack(iter(struct.iter_unpack("<4I",raw)),s,labels,mode,m)
                    if i==133:
                        assert unpack(tape,s,labels,mode,m)==witness
                    used.append(witness)
                    leaves+=s[5]
                # Check all labels in the saved examples, and additional
                # actual turn and keep words on every other live row.
                z,turn,_,_=labels
                sel=range(n) if i==133 else sorted({int(np.flatnonzero(turn==t)[j]) for t in (0,1) for j in (0,-1)})
                b,d=bank[256*g+i]
                probe=getattr(dll,"eik_"+run.FN[g])
                for j in sel:
                    x=int(z[j])
                    y=w+S+(x%L if g==2 else L-1-x%L)
                    k=(d+int(labels[2][j])//(1<<25))%R//256
                    actual=y-k+int(turn[j]) if g==2 else (0x3f000000,0x3e800000)[g]+k-int(turn[j])
                    assert probe(y)==actual
                    total+=1
            assert {"population":stats,"enabled":live,"feasible":[0,0]}==h["summary"][g]
            prior_sums.append(stats)
    assert next(tape,None) is None
    return {"audit":run.sha("audit.py"),"c":run.sha("replay.c"),"result":run.sha("result.json"),
            "pins":PIN,"compiler":info,"classes":prior_sums,"other_truth_matches":dict(matched),
            "words":3*256*L,"guard":labelled,"exact_calls":total,"vetoes":len(used),"leaves":leaves,
            "witness_counts":[min(used),max(used),sum(used)]}


def collect(labels,mode,m):
    z,turn,prod,_=labels
    a=(U*(4*L))()
    cells=np.ctypeslib.as_array(a).reshape((2,-1,2))
    cells[mode,:len(z),0]=z
    cells[mode,:len(z),1]=(turn*(m//2)-mode*prod)%m
    return a


if __name__=="__main__":
    report=run_all()
    if "--write" in sys.argv:
        run.save("audit.json",report)
    else:
        assert report==json.loads((HERE/"audit.json").read_bytes())
    print({k:v for k,v in report.items() if k not in ("pins","compiler")})
