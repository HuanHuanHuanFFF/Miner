"""Read encoded cells directly and check using a different exponential enclosure."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
from hashlib import sha256
from math import ceil
import json
from pathlib import Path
import struct

HERE=Path(__file__).resolve().parent
M=1<<23
BASE=0xbf800000
HALF=1<<14


def value(f,n):
    # Direct negative exponential and adjacent representables. No table generator.
    with localcontext() as ctx:
        ctx.prec=72
        v=(-(D(1)+D(n)/M)*(1+(f==2))).exp()
        z=F(v.next_minus()),F(v.next_plus())
    def fn(x):
        return (x,x/(1+x),(1-x)/(1+x))[f]
    return sorted(map(fn,z))


def signed(x):
    return (x+(1<<31))%(1<<32)-(1<<31)


def cell(f,j,b,d):
    center=j*32768
    w=BASE+center
    k=(0x3e000000,0x3dc00000,0x3f000000)[f]
    carrier=(-384,-320,128)[f]
    a=(b%512)*(-1 if f==2 else 1)
    grid=[(t,value(f,center+t)) for t in range(-HALF,HALF+1,1024)]
    lo=min(v for _,pair in grid for v in pair)
    hi=max(v for _,pair in grid for v in pair)
    e=0
    while lo<F(2)**e:
        e-=1
    if hi>=F(2)**(e+1):
        assert a==0 and d==0 and (carrier+F(signed(b)//16384,1024))%256==0
        assert w%256==0
        return None
    s=1<<(31-e)
    L=signed(b+w*a)
    for x in (-HALF,HALF-1):
        assert signed(b+(w+x)*a)==L+x*a
        assert abs((L+x*a)//16384)*HALF<1<<31
    ideal=lambda y:((126+e)*M-k)*256+s*y
    assert ideal(lo)>0 and ideal(hi)<(1<<32)-170
    # Choose the integer lift from the center, then use it for the whole cell.
    lift=round((ideal(grid[16][1][0])+F(289,2)-d-carrier*w)/(1<<32))
    worst=F()
    for t,pair in grid:
        p=d+lift*(1<<32)+carrier*(w+t)+F((L+a*t-8192)*t,1<<24)-F(289,2)
        worst=max(worst,*[abs(p-ideal(y)) for y in pair])
    # Direct interval polynomial for y'', no Lipschitz estimate.
    poly=([0,1],[0,1,-3,2],[0,-2,0,2])[f]
    bounds=[sum(c*(lo if (c>=0)==side else hi)**n for n,c in enumerate(poly)) for side in (True,False)]
    bend=max(abs(F(s*v,M*M)-F(a,M)) for v in bounds)
    total=worst+bend*1024**2/8+F(17,2)
    assert total<16,(f,j,float(total))
    return ceil(total*10**6)


if __name__=="__main__":
    raw=(HERE/"bank.bin").read_bytes()
    items=list(struct.iter_unpack("<II",raw))
    assert len(items)==765
    rows=[[cell(f,j+1,*items[255*f+j]) for j in range(255)] for f in range(3)]
    out={"driver":sha256(Path(__file__).read_bytes()).hexdigest(),"table":sha256(raw).hexdigest(),
         "active":[sum(v is not None for v in line) for line in rows],
         "max_micro":[max(filter(None,line)) for line in rows],"error_micro":rows}
    (HERE/"audit.json").write_bytes((json.dumps(out,indent=2)+"\n").encode())
    print(out["active"],out["max_micro"])
