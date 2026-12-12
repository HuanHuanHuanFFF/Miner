"""Independent Decimal intervals and exact mask populations in all 384 active strata."""
import os
for name in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS"):
    os.environ[name]="1"
from decimal import Decimal,localcontext
from fractions import Fraction as F
import gzip
import json
from pathlib import Path
import struct
import numpy as np
from synth import HERE,S,M,N,BASE,bank,sha,stamp,dump


def bounds(g,j):
    d=(Decimal(1)+Decimal(j)/512).exp()
    def proj(z):
        return (z,1/z,1-1/(1+z),1/(1+z),(z*z-1)/(z*z+1))[g]
    return sorted((proj(F(d.next_minus())),proj(F(d.next_plus()))))


def certify(g,j,b,d):
    left=bounds(g,2*j)
    mid=bounds(g,2*j+1)
    right=bounds(g,2*j+2)
    ymin,ymax=min(left+right),max(left+right)
    E=next(i for i in range(-8,8) if F(2)**i<=ymin<F(2)**(i+1))
    if not (b or d):
        assert ymax>F(2)**(E+1)
        return 0.
    assert ymax<F(2)**(E+1)
    y,z=mid
    a=b&511
    s=1 if g in (0,1,3) else -1
    i=j*N+N//2
    r=M-1-i if g in (1,3) else i
    w=BASE+i+(S if g in (1,3) else 0)
    L=(b+(a*w if g==0 else -a*w))%(2*S)
    assert 0<=L-a*N//2 and L+a*N//2<2*S
    scale=1<<(31-E)
    offset=256*((126+E)*M-bank.K[g])
    center=scale*y+offset
    assert scale*ymin+offset>0 and scale*ymax+offset<2*S-170
    d1=y if g<2 else y-y*y if g<4 else 1-y*y
    d2=y if g<2 else y-3*y*y+2*y**3 if g<4 else -2*y+2*y**3
    h=F(1,512)
    p=F(L*r,M)+d-F(289,2)
    p+=2*S*round((center-p)/(2*S))
    ridge=scale*d2/2-s*a*M
    shape=max(abs(center-p),abs(center-p+ridge*h*h))
    # Taylor with signed linear residual; positive exp and sigmoid use |f'''|<=ymax.
    bound=shape+abs(scale*d1-L-s*a*r)*h+F(1,2)+2*scale*(z-y)
    bound+=scale*h**3*(ymax if g<4 else F(2,3))/6
    assert bound<16
    return float(bound)


def main():
    start=stamp()
    src=(HERE/"host.json").read_bytes()
    doc=json.loads(src)
    assert all(sha((HERE/n).read_bytes())==v for n,v in doc["files"].items())
    cells=list(struct.iter_unpack("<II",(HERE/"bank.bin").read_bytes()))
    lanes=[]
    with localcontext() as ctx:
        ctx.prec=68
        for g in range(5):
            peak=0
            populations=[0]*64
            offset=np.arange(N,dtype=np.int64)
            for j in range(256):
                b,d=cells[g*256+j]
                peak=max(peak,certify(g,j,b,d))
                t=j*N+offset
                neg=g in (1,3)
                w=BASE+t+(S if neg else 0)
                L=(b+(1 if g==0 else -1)*(b&511)*w)%(2*S)
                p=d+((M-1-t if neg else t)*L//M)
                populations[j//4]+=int(np.count_nonzero(p&224))
            assert sum(populations)==doc["hits"][g]
            lanes.append({"g":g,"peak":peak,"hits":populations})
    assert doc["hits"][4]==doc["hits"][5]
    # Reconstruct every stored natural comparison independent of the probe C.
    n=0
    for f,w,y,a,b in struct.iter_unpack("<5I",gzip.decompress((HERE/"host.u32le.gz").read_bytes())):
        if w//M%256!=127: continue
        g=min(4,2*f+w//S)
        v=w%(S if f==2 else 2*S)
        t=v%M
        B,D=cells[256*g+t//N]
        L=(B+(1 if g==0 else -1)*(B%512)*v)%(2*S)
        r=M-1-t if g in (1,3) else t
        p=(D+r*L//M)%(2*S)
        z=1 if not p&224 else bank.K[g]+(w//S*S if f==2 else 0)+p//256
        assert z==a and (z==1 or z==y) and b==(z if w>=S else 0)
        n+=1
    dump("audit.json",{"start":start,"finish":stamp(),"driver":sha(Path(__file__).read_bytes()),
          "host":sha(src),"independent_rows":1280,"reference_grid_inside":n,"counts":lanes})
    print([(x["g"],x["peak"],sum(x["hits"])) for x in lanes],n)


if __name__=="__main__":
    main()
