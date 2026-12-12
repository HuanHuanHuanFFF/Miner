"""Fixed carrier plus a signed residual plane; Q160 knot certificates."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from math import ceil
from pathlib import Path
import json
import struct
import sys

HERE=Path(__file__).resolve().parent
P=HERE.parent/"raw-stair"
PINS={"host.py":"33dea0c9ab7503e7144bab03455c9568077b38c2bb26fccc855c311732411763",
      "machine.py":"567a38648313404b198d8f9389c9231d4ee53b9cb89f9d8562c10ffb189d6eb3",
      "bank.py":"48a439123c1481f2770e3901a198925c49de80e279fdad36c2323c3026939f25"}


def sha(n):
    return sha256((HERE/n).read_bytes()).hexdigest()


def save(n,x):
    (HERE/n).write_bytes((json.dumps(x,indent=2)+"\n").encode())


assert all(sha(P/n)==v for n,v in PINS.items())
sys.path.insert(0,str(P))
import bank,host,machine
sys.path.pop(0)
from bank import FN, M, S, stamp
TARGET=("exp_p","sig_p","tan_p")
ARCH=("rv32im","thumbv6m")
BASE=0xbf800000
T,N,Q,D=16384,32768,1<<32,1<<24
COARSE=(-384,-320,128)
K=(0x3e000000,0x3dc00000,0xbf000000)
knot=lru_cache(None)(bank.curve)


def row(f,i):
    g=(1,3,4)[f]
    w=BASE+i*N
    c=COARSE[f]
    mid=16*i
    doc={"mid":f"{w:08x}"}
    def stop(reason):
        # Low byte of coarse*w + m/1024 always zero here. A possible
        # modular wrap by 2^32 changes m/1024 by a multiple of 256.
        return (1<<30 if f==1 else S,0),doc|{"state":reason}
    starts,ends=knot(g,mid-8),knot(g,mid+8)
    if starts[2]!=ends[2]:
        return stop("seam")
    lo,hi,e=knot(g,mid)
    scale=1<<(31-e)
    y=(lo+hi)/2
    a1,a2,a3=bank.derivatives(g,y)
    # u=t/T. Project u^3 on 3u/4 before centering the derivative truncation.
    ideal=(scale*a1/M-c)*D+F(3,4)*D*scale*a3*F(T*T,6*M**3)
    beta=scale*a2/M
    a=round(beta)
    assert a>=0 if f!=2 else a<=0
    if abs(a)>=512:
        return stop("field")
    # L(w)=b+a*w mod 2^32, b mod 512 = |a|.
    residue=abs(a)+w*a
    L=residue+512*round((ideal+8192-residue)/512)
    b=(L-w*a)%Q
    assert b%512==abs(a)
    x0,x1=sorted((L-a*T,L+a*(T-1)))
    prod=max(abs(x0>>14),abs(x1>>14))*T
    doc.update(a=a,L=L,range=[x0,x1],abs_product=prod)
    if not (-S<=x0<=x1<S and prod<S):
        return stop("range")
    z=(beta-a)*F(T*T,D)
    center=sum(bank.target(g,(lo,hi,e)))/2
    d=round(center-c*w+F(289,2)+z/2)
    # Bound the actual encoded polynomial relative to the true Q8 rank,
    # using linear interpolation of the error on 16 subintervals.
    worst=F(0)
    for j in range(-8,9):
        t=j*2048
        lv,hv=bank.target(g,knot(g,mid+j))
        assert lv>0 and hv<Q-170
        est=d+c*(w+t)+F((L+a*t-8192)*t,D)-F(289,2)
        worst=max(worst,abs(est-lv),abs(est-hv))
    yl=min(starts[0],ends[0])
    yh=max(starts[1],ends[1])
    # The y-polynomial f'' has Lipschitz constant <=4 for all three functions.
    c2=bank.derivatives(g,(yl+yh)/2)[1]
    second=(abs(scale*c2/M-a)+2*(yh-yl)*scale/M)*2/D
    rem=second*(2048**2)/8
    err=worst+rem+8+F(1,2)
    doc.update(bound_micro=ceil(err*10**6),knot_micro=ceil(worst*10**6),rem_micro=ceil(rem*10**6))
    if err>=16:
        return stop("error")
    return (b,d%Q),doc|{"state":"active"}


def build():
    tables=[]
    charts=[]
    for f in range(3):
        cells,docs=zip(*(row(f,i) for i in range(1,256)))
        tables.extend(cells)
        valid=[x for x in docs if x["state"]=="active"]
        charts.append({"fn":FN[f],"counts":dict(Counter(v["state"] for v in docs)),
                       "max_bound_micro":max(x["bound_micro"] for x in valid),
                       "max_product":max(x["abs_product"] for x in valid),"rows":list(docs)})
    raw=b"".join(struct.pack("<II",*v) for v in tables)
    inc=("static const struct pair bank[765] = {\n"+
         "".join("  {%du,%du},\n"%v for v in tables)+"};\n").encode()
    return raw,inc,charts


if __name__=="__main__":
    start=stamp()
    raw,inc,charts=build()
    (HERE/"bank.bin").write_bytes(raw)
    (HERE/"bank.inc").write_bytes(inc)
    save("design.json",{"start":start,"finish":stamp(),"helpers":PINS,"charts":charts,
         "files":{n:sha(n) for n in ("PLAN.md","design.py","core.c","bank.bin","bank.inc")}})
    for c in charts:
        print(c["fn"],c["counts"],c["max_bound_micro"],c["max_product"])
