"""Read only packed coefficients; independent polynomial interpolation certificate."""
from decimal import Decimal,localcontext
from fractions import Fraction as F
import json
import gzip
import struct
from pathlib import Path
from run import HERE,D,N,S,K,LO,HI,sha,dump,stamp


def point(z):
    w=LO+z
    e=(w>>23)-383
    x=Decimal(8388608+w%8388608)/Decimal(1<<(23-e))
    y=(-x).exp()
    a,b=F(y.next_minus()),F(y.next_plus())
    E=a.numerator.bit_length()-a.denominator.bit_length()
    if a<F(2)**E:E-=1
    assert b<F(2)**(E+1)
    offset=32*((126+E)*8388608-K)
    return offset+a*(1<<(28-E)),offset+b*(1<<(28-E)),e,E,offset


def verify(buf):
    peak=0
    count=0
    for i,(b,a,d) in enumerate(struct.iter_unpack("<III",buf)):
        z=i*N
        start=point(z)
        end=point(z+N-1)
        if b==a==d==0:
            assert start[3]!=end[3]
            continue
        assert start[2:]==end[2:] and start[0]<2*S-18 and end[0]>0
        c=b%256
        l=(b-c*z+S)%(2*S)-S
        r=(z+D//2)%D-D//2
        assert l-c*N>=-S and r+N<=D//2
        a-=2*S*round(F(a*D+r*l,D*2*S))
        # g(x)=d+u*(A-1/2+u*(l-c*x)); x is local input offset.
        def real(u,h):
            return u*(a-F(1,2)+u*h)
        d+=2*S*round((start[0]+17-d-real(F(r,D),l))/(2*S))
        peakrow=F(0)
        dx2=F(2)**(2*start[2]-46)
        second=[]
        offset=start[4]
        # Derivative of f''-g'' bounded with a third derivative on each subinterval.
        step=512
        for j in range(129):
            k=min(j*step,N-1)
            lo,hi,*_=point(z+k)
            u=F(r+k,D)
            h=l-k*c
            p=d+real(u,h)-17
            peakrow=max(peakrow,abs(p-lo),abs(p-hi))
            d2=F(2*h,D**2)-4*c*u/D
            second.extend([abs((y-offset)*dx2-d2) for y in (lo,hi)])
            # Approximate inner signed argument; leave headroom between nodes.
            assert abs(a+u*h)+step*(F(S,D)+F(c,2))+1<S
        third=(start[1]-offset)*F(2)**(3*start[2]-69)+F(6*c,D**2)
        bound=peakrow+(max(second)+third*step)*step**2/8+F(max(abs(r),abs(r+N)),2*D)
        assert bound<1,(i,float(bound))
        peak=max(peak,float(bound))
        count+=1
    return count,peak


def main():
    start=stamp()
    doc=json.loads((HERE/"host.json").read_bytes())
    assert all(sha((HERE/n).read_bytes())==v for n,v in doc["files"].items())
    with localcontext() as c:
        c.prec=62
        count,peak=verify((HERE/"bank.bin").read_bytes())
    assert count==doc["active"]
    target=json.loads((HERE/"target.json").read_bytes())
    assert sha((HERE/"target.u32le.gz").read_bytes())==target["trace"]
    print(count,peak,doc["fallbacks"])
    dump("audit.json",{"start":start,"finish":stamp(),"script":sha(Path(__file__).read_bytes()),
         "active_rows":count,"independent_bound":peak,"subintervals":128,
         "inputs":{p:sha((HERE/p).read_bytes()) for p in ("host.json","target.json","bank.bin")}})


if __name__=="__main__":
    main()
