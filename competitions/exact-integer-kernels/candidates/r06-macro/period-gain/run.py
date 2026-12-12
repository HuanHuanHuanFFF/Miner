"""One periodic gain shared by eleven output seams; integer enclosure and natural census."""
from datetime import datetime
from decimal import Decimal,localcontext
from fractions import Fraction as F
from hashlib import sha256
import gzip
import json
from math import factorial
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
from types import ModuleType

HERE=Path(__file__).resolve().parent
P=HERE.parent/"carry-span"
M,N,C,S=1<<28,1<<19,3098164009,1<<31
HI,LO=0xc0ffffff,0xbf000000
PINS={"design.py":"d6c356ba2499b63eacb2a2a64a391685d85d733a2cbf824d92401bb6df5fc7ab",
      "measure.py":"1ef281ccf2cc851b315aab2de77f3a5872f5747e36a89e75f9d903ae884ab507"}


def sha(b):return sha256(b).hexdigest()
def stamp():return datetime.now().astimezone().isoformat(timespec="seconds")
def dump(n,d):(HERE/n).write_bytes((json.dumps(d,indent=2)+"\n").encode())


assert all(sha((P/n).read_bytes())==h for n,h in PINS.items())
sys.dont_write_bytecode=True
sys.path.insert(0,str(P))
import design as prev
sys.path.pop(0)


def table():
    # Generate by Decimal; certify constants below with independent rational bounds.
    buf=bytearray()
    with localcontext() as ctx:
        ctx.prec=80
        ln=Decimal(2).ln()
        for j in range(512):
            m=j*N+N//2
            e=Decimal(2)**((Decimal(m)+Decimal(".32"))/M)
            a=round(16*N*(e*ln-1)+Decimal(".5"))
            c=round(N*N*ln**2*e/(2*M))
            d=round(16*(M*(e-1)-m+17)-Decimal("7.5"))
            assert -(1<<22)<=a<1<<22 and 0<=c<512 and -S<=d<S
            buf.extend(struct.pack("<ii",a*512+c,d))
    return bytes(buf)


def cert(buf):
    l=sum(F(2,(2*i+1)*3**(2*i+1)) for i in range(70))
    h=l+F(9,4*141*3**141)
    assert 0<S/h-C<S/l-C<F(36,100)
    Q=1<<160
    assert 2*Q<factorial(51)
    def exp(x):
        a=t=Q
        for k in range(1,51):
            t=t*x//(k*Q)
            a+=t
        return F(a,Q)
    ephase=2*h*(F(18,100)+F(1,32))+(2*h-1)*F(15,32)
    eq=F()
    max_v,max_d=0,0
    for j,(b,d) in enumerate(struct.iter_unpack("<ii",buf)):
        m=N*j+N//2
        rho=(m+F(8,25))/M
        low=exp(int(rho*l*Q))
        high=exp(int(rho*h*Q)+1)+F(101,Q)
        v,c=b>>9,b&511
        # Cumulative error around the actual packed coefficients.
        ec=max(abs(M*(u-1)-m+17-F(15,32)-F(d,16)) for u in (low,high))
        el=max(abs(N*(ln*u-1)-F(2*v-1,32)) for ln,u in ((l,low),(h,high)))
        eb=max(abs(F(N*N,2*M)*ln*ln*u-c) for ln,u in ((l,low),(h,high)))
        eq=max(eq,ec+(el+F(1,32))/2+eb/4+M*h**3*F(1,1024)**3/3)
        max_v=max(max_v,abs(v)+c*8)
        max_d=max(max_d,abs(d))
    assert max_v+max_d+16<S and ephase+eq<1
    return {"coefficient_error_bound":0.36,"phase_bound":float(ephase),
            "max_residual_error":float(eq),"total_Q5_bound":float(ephase+eq),
            "v_bound":max_v,"d_bound":max_d}


def model(w,buf,nibble=True):
    if not LO<=w<=HI:return 0
    x=((w&0x7fffff)|8388608)<<(((w-LO)>>23)+5)
    t=~(x*C)
    p=t>>32
    n=(t>>28)&15 if nibble else 8
    b,d=struct.unpack_from("<ii",buf,((p>>19)&511)*8)
    r=p%N-N//2
    v=(b>>9)+((b%512*r)>>15)
    y=p+((d+v*r//N+n)>>4)
    return 0x3f800000+(y>>5) if y%32>=2 else 1


def inputs(old):
    words=set(old["rv32im","exp"])
    edges={}
    for j in range(1,12):
        a,b=LO,HI
        while a+1<b:
            m=(a+b)//2
            _,_,_,e=prev.ordinate(HI-m)
            if e < -j:b=m
            else:a=m
        edges[j]=b
        words.update(range(b-64,b+65))
    # All local table switches, both sides of each, across all four input binades.
    for q in range(1,12*512):
        x=-(-(q*N*(1<<32))//C)
        if not (1<<28)<=x<(1<<32):continue
        e=x.bit_length()-29
        w=LO+(e<<23)+((x>>(e+5))&0x7fffff)
        words.update((w-1,w,w+1))
    for i in range(5):
        w=LO+i*(1<<23)
        words.update(range(w-4,w+5))
    return words,edges


def main():
    start=stamp()
    buf=table()
    bounds=cert(buf)
    (HERE/"bank.bin").write_bytes(buf)
    old,dev,pins=prev.src.host.history()
    words,edges=inputs(old)
    # Reuse just the frozen driver. Redirect its output and instantiate the shorter array.
    m=ModuleType("host_engine")
    text=(P/"measure.py").read_text(encoding="utf-8")
    assert text.count("bank[4096]")==1
    text=text.replace("bank[4096]","bank[512]")
    sys.path.insert(0,str(P))
    exec(compile(text,str(P/"measure.py"),"exec"),m.__dict__)
    sys.path.pop(0)
    m.HERE=HERE
    with TemporaryDirectory(dir=HERE) as tmp:
        rows,hits,cc=m.native(Path(tmp),words,buf)
    mistakes=[]
    delta=0
    for w,y,a in rows:
        assert model(w,buf)==a
        n=model(w,buf,False)
        delta+=int(a!=n)
        if n>=2 and n!=y:
            mistakes.append((w,y,n))
    raw=gzip.compress(b"".join(struct.pack("<III",*x) for x in rows),mtime=0)
    (HERE/"grid.u32le.gz").write_bytes(raw)
    window=set(v+k for v in edges.values() for k in range(-64,65))
    result={"start":start,"finish":stamp(),"sources":PINS,"kit":prev.src.host.PINS,
          "dev":pins,"cc":cc,"bounds":bounds,"table_bytes":len(buf),"hits":hits,
          "total_hits":sum(hits),"sweep":HI-LO+1,"grid":len(rows),"edges":edges,
          "edge_hits":sum(a>=2 and w in window for w,y,a in rows),"edge_words":len(window),
          "actual_fallbacks":sum(a<2 for w,y,a in rows),"constant_8_ablation":{"changes":delta,
          "wrong":len(mistakes),"witnesses":mistakes[:4]},
          "files":{p:sha((HERE/p).read_bytes()) for p in ("PLAN.md","run.py","core.c","generated.c",
                                                      "bank.bin","grid.u32le.gz")}}
    print(start,stamp(),bounds,sum(hits),len(rows),len(mistakes))
    dump("host.json",result)


if __name__=="__main__":
    main()
