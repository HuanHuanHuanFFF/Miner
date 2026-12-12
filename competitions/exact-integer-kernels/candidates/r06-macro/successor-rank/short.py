"""Can further trading the affine phase multiply away pay off?"""
import json
from bound import HERE,ROOT,N,load,sha,save,tied


def main():
    proof=load("successor-rank/bound.json")
    old=load("terminal-shift/screen.json")
    prev=sha(ROOT/"terminal-shift/screen.json")
    assert prev=="80c787ea298580fffd1360f7770308db53cfde8853588b7abf99c948c891a191"
    pieces=load("winding-rank/refine.json")["rows"]
    prior={(g,w):n for g,w,n,_ in old["caps"]}
    loss={}
    rows=[]
    for (g,w,parts),r in zip(pieces,proof["parts"],strict=True):
        assert [g,w]==r[:2]
        # Split into adjacent pairs (plus at most two endpoints).
        # Unit-stride q changes only at multiples of 2^s, s>=1, so
        # choose the parity that keeps q constant within each pair.
        plate=sum(n//2+1 for n,*_ in parts)
        choices=[N-plate,r[5],prior[g,w]]
        loss[g,w]=min(choices)
        rows.append([g,w,*choices])
    n=sum(v*(1+(g==4)) for (g,w),v in loss.items())
    price=tied.prices(load("winding-rank/front.json"))[1](loss)
    print(n,price["8K"][:3],price["front"][0])
    save("short.json",{"script":sha("short.py"),"bound":sha("bound.json"),"prior":prev,
                       "cost":price,"rows":rows,"lost":n})


if __name__=="__main__":
    main()
