"""State budget for starts of pairs of successful calls, not for all calls."""
from hashlib import sha256
from fractions import Fraction as F
from math import isqrt
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
N,U,P=1<<20,1<<32,1<<120
PINS={"winding-rank":"7a3df5f19aa0814c68f81212289007ec04aa0cfc89403a1b73bf97ba701cff1e",
      "phase-planes":"8474c006b9b4d93a25338f5eebbfa7cdfb6be488ba553553c66d1d72ad9e5856"}


def sha(p):
    return sha256((HERE/p).read_bytes()).hexdigest()


def save(n,data):
    raw=(json.dumps(data,separators=(",",":"))+"\n").encode()
    if "--emit" in sys.argv:
        (HERE/n).write_bytes(raw)
    else:
        assert (HERE/n).read_bytes()==raw


for name,h in PINS.items():
    root=ROOT/name
    assert sha(root/"SHA256SUMS")==h
    for row in (root/"SHA256SUMS").read_text().splitlines():
        z,key=row.split(maxsplit=1)
        assert sha(root/key)==z
sys.path.insert(0,str(ROOT/"winding-rank"))
import tied
sys.path.pop(0)


def cap(cell):
    n,v,V,K=cell
    assert V-v<=256*P and (n-1)*(V-v)+122*P<U*P
    # An affine decoder has at most four distinct increments for each
    # positive step. All pairs are counted, irrespective of their states.
    pairs=0
    d=1
    while d<n:
        count=min(d,n-d)
        pairs+=min(count*(2*(n-d)-count+1)//2,count*4*(1+122*P//(K*d)))
        d*=2
    affine=min(n,(1+isqrt(1+8*pairs))//2)
    # Any nonzero |c|<=128; the state is an affinely advanced high
    # interval, arithmetic or logical. A fixed lag gives <=4 increments.
    options=[]
    total=0
    for k in (1,2,3):
        spread=k*(V-v)+122*P
        assert 2*128*4096*4095*P+spread<U*P
        # For T>=1024 the two far denominators have magnitude >=511.
        # For T<1024 the entire state already fits in 512 codes.
        extra=4+spread*(3*511+4)//(4*511*P)
        total+=extra
        states=max(512,total)
        h=tied.upper(*cell,states,61)
        options.append([k,states,h,min(n,(n+k*(h+1))//(k+1))])
    return [affine,options,max(affine,min(t[3] for t in options))]


def load(n):
    return json.loads((ROOT/n).read_bytes())


def main():
    model=tied.prices(load("winding-rank/front.json"))[1]
    doc=load("winding-rank/refine.json")
    small=load("phase-planes/couple.json")["summary"]["61"]["caps_loss"]
    old=load("phase-planes/bridge.json")["results"]["61"]["counts"]
    rows=[]
    for (g,w,parts),(x,y,best),(p,q,r,prev) in zip(doc["rows"],small,old,strict=True):
        cards=[cap(cell) for cell in parts]
        low=max(x,p)
        old_long=min(max(y,q),r)
        linear=N-sum(c[0] for c in cards)
        one=N-sum(c[1][0][-1] for c in cards)
        joint=N-sum(c[-1] for c in cards)
        assert best==min(low,old_long)
        lift=min(low,max(joint,old_long))
        rows.append([g,w,cards,low,old_long,linear,min(low,max(min(linear,one),old_long)),lift])
    stats={}
    for tag,i in (("linear",5),("single",6),("joint",7)):
        caps={(r[0],r[1]):r[i] for r in rows}
        rates=model(caps)
        misses=sum(t*(1+(g==4)) for (g,w),t in caps.items())
        print(tag,misses,rates["8K"][3:6],rates["front"][4])
        stats[tag]={"loss":misses,"prices":rates}
    save("bound.json",{"source":sha("bound.py"),"plan":sha("PLAN.md"),"pins":PINS,"parts":rows,"stats":stats})


if __name__=="__main__":
    main()
