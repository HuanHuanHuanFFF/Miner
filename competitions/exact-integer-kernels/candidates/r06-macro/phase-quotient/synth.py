"""Whole-binade oriented fraction times a packed affine word. No other table."""
from datetime import datetime
from fractions import Fraction as F
from hashlib import sha256
import gzip
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
S,M,N=1<<31,1<<23,1<<15
BASE=0x3f800000


def stamp():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def sha(b):
    return sha256(b).hexdigest()


def dump(n,v):
    (HERE/n).write_bytes((json.dumps(v,indent=2)+"\n").encode())


PINS={"host.py":"33dea0c9ab7503e7144bab03455c9568077b38c2bb26fccc855c311732411763",
      "machine.py":"567a38648313404b198d8f9389c9231d4ee53b9cb89f9d8562c10ffb189d6eb3",
      "bank.py":"48a439123c1481f2770e3901a198925c49de80e279fdad36c2323c3026939f25"}
P=HERE.parent/"raw-stair"
assert all(sha((P/n).read_bytes())==h for n,h in PINS.items())
sys.dont_write_bytecode=True
sys.path.insert(0,str(P))
import bank,host,machine
sys.path.pop(0)


def row(g,j):
    # bank.curve(g,i) evaluates 1+i/4096 by directed Q160 Taylor intervals.
    mid=j*N+N//2
    neg=g in (1,3)
    w=(S if neg else 0)+BASE+mid
    r=M-1-mid if neg else mid
    p=bank.curve(g,16*j)
    q=bank.curve(g,16*j+16)
    if p[2]!=q[2]:
        return (0,0),{"state":"seam"}
    lo,hi,e=bank.curve(g,16*j+8)
    l0,h0=bank.target(g,p)
    l1,h1=bank.target(g,q)
    assert min(l0,l1)>0 and max(h0,h1)<2*S-170
    scale=1<<(31-e)
    y=(lo+hi)/2
    fp,fpp,_=bank.derivatives(g,y)
    f1=abs(fp)*scale
    f2=fpp*scale/(2*M)
    a=round(abs(f2))
    sign=1 if g in (0,1,3) else -1
    assert a<512
    inc=1 if g==0 else -1
    # b low 9 bits hold the unsigned curvature; choose remaining bits to
    # fit the center derivative, and recenter the exact intercept afterward.
    ideal=f1-sign*a*r
    base=inc*w*a+a
    L=base+512*round((ideal-base)/512)
    b=(L-inc*w*a)%(2*S)
    assert (b&511)==a
    if not a*N//2<=L<2*S-a*N//2:
        return (0,0),{"state":"range","a":a,"L":L}
    T=scale*y+256*((126+e)*M-bank.K[g])
    quad=(f2-sign*a)*F((N//2)**2,M)
    d=round(T-F(L*r,M)+quad/2+F(289,2))%(2*S)
    # Unit Lipschitz bound for |f'| as a polynomial of y is 2, for f'' 4.
    h=F(N//2,M)
    third=max(p[1],q[1]) if g<4 else F(2,3)
    limit=(1+abs(quad)/2+abs(L-ideal)*h+scale*(hi-lo)*(1+2*h+2*h*h)
           +scale*third*h**3/6)
    assert limit<16
    return (b,d),{"state":"ok","a":a,"L":L,"bound":float(limit)}


def main():
    start=stamp()
    charts=[]
    cells=[]
    for g in range(5):
        values=[]
        for j in range(256):
            bd,rec=row(g,j)
            cells.append(bd)
            values.append(rec)
        valid=[v for v in values if v["state"]=="ok"]
        head={"g":g,"active":len(valid),"seam":sum(v["state"]=="seam" for v in values),
              "range":sum(v["state"]=="range" for v in values),"peak":max(v["bound"] for v in valid),
              "a_bounds":[min(v["a"] for v in valid),max(v["a"] for v in valid)]}
        print(head)
        charts.append(head|{"rows":values})
    table=b"".join(struct.pack("<II",*p) for p in cells)
    (HERE/"bank.bin").write_bytes(table)
    definition=("static const struct cell bank[1280]={\n"+",\n".join(
                      "{%du,%du}"%p for p in cells)+"};\n").encode()
    src=(HERE/"core.c").read_bytes().replace(b"/* TABLE */",definition)+host.DRIVER
    (HERE/"generated.c").write_bytes(src)
    old,dev,pins=host.history()
    with TemporaryDirectory(dir=HERE) as tmp:
        rows,hits,cc=host.exercise(Path(tmp),src,old)
    flow=gzip.compress(b"".join(struct.pack("<5I",*r) for r in rows),mtime=0)
    (HERE/"host.u32le.gz").write_bytes(flow)
    out={"start":start,"finish":stamp(),"sources":PINS,"dev":pins,"kit":host.PINS,
         "files":{n:sha((HERE/n).read_bytes()) for n in
                  ("PLAN.md","core.c","generated.c","synth.py","bank.bin","host.u32le.gz")},
         "charts":charts,"columns":["f","w","ref","paired","negative"],**cc,
         "words":len(rows),"fallbacks":sum(r[3]<2 for r in rows),"hits":hits,"crosscheck":6*M}
    dump("host.json",out)
    print(start,stamp(),hits,len(rows))


if __name__=="__main__":
    main()
