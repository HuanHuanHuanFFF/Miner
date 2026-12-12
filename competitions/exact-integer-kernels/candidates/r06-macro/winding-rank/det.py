"""Equal-state winding determinant. A single real affine rank plus an arbitrary state."""
from fractions import Fraction as F
from math import isqrt
from hashlib import sha256
from importlib import util
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
U=1<<32
N=1<<20


def sha(p):
    return sha256((HERE/p).read_bytes()).hexdigest()


def api():
    p=ROOT/"feedback-shape/bound.py"
    assert sha(p)=="b6e4254918fa9e4959deb7ebf905047cabd87f86961a2e3d522c9a398e7c3ec4"
    s=util.spec_from_file_location("shapes",p)
    h=util.module_from_spec(s)
    s.loader.exec_module(h)
    return h


def save(n,x):
    raw=(json.dumps(x,separators=(",",":"))+"\n").encode()
    if "--emit" in sys.argv:
        (HERE/n).write_bytes(raw)
    else:
        assert (HERE/n).read_bytes()==raw,n


def capacity(n,v,V,K,m,W):
    if m>=n:
        return n
    # At h hits some consecutive equal-state pair has gap <=m(n-1)/(h-m).
    # Every second equal-state gap e with e*(d*(V-v)+W)<U-W*d
    # has the same effective slope. Clusters with this slope have total
    # vertical length <=W per cluster, even when wider than the gap.
    shift=V-v
    def enough(h):
        if h<=m:
            return True
        d=min(n-1,m*(n-1)//(h-m))
        cut=-(-(U-W*d)*shift.denominator//(d*shift.numerator+W*shift.denominator))
        if cut<=0:
            return True
        bands=m*(1+(n-1)//cut)
        # The vertical intervals may overlap. On either monotone side
        # their inverse image has measure <= sqrt(2*W*bands/K).
        return h<=2*bands or (h-2*bands)**2*K.numerator<=8*W*bands*K.denominator
    a,b=m,n+1
    while a+1<b:
        k=(a+b)//2
        if enough(k):
            a=k
        else:
            b=k
    return a


def main():
    p=api()
    p.load("terminal-shift/screen.py")
    prices=p.load("terminal-shift/price.py")
    source=list(p.pieces())
    def trial(m,W):
        rows=[]
        counts=[]
        for g,w,parts in source:
            limits=[capacity(*x,m,W) for x in parts]
            rows.append(limits)
            counts.append([g,w,N-sum(limits)])
        return {"rows":rows,"cost":p.charge(prices,counts)}
    data={}
    for W in (61,2):
        for bits in (8,10,12,14,15):
            v=trial(1<<bits,W)
            c=v["cost"]
            print(W,bits,c["miss"],[round(c["ratio"]["8K"][k],6) for k in (4,6,8)],flush=True)
            data[f"{W}/{bits}"]=v
    save("det.json",{"script":sha("det.py"),"plan":sha("PLAN.md"),
                      "parent":sha(ROOT/"feedback-shape/bound.py"),"pins":p.PINS,"cases":data})


if __name__=="__main__":
    main()
