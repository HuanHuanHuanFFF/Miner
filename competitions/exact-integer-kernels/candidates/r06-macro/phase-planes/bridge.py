"""Cover s=19 with the denominator-eight carry patterns, then join a 12-bit state."""
from math import gcd
import json
from planes import HERE,ROOT,j,np,sha,save,billing,planes


def orientations():
    forms=set()
    for h in (1,2,4,8):
        for a in range(h):
            for b in range(h):
                y=tuple((a*x+b)//h for x in range(16))
                # y -> x-y is unimodular, and preserves the six-term
                # bivariate quadratic space and all its integral moments.
                y=min(y,tuple(x-v for x,v in enumerate(y)))
                forms.add(y)
    # The all-zero direction produces affine features, which the
    # denominator-two model already includes by setting its y terms to 0.
    assert (0,)*16 in forms and tuple(x//2 for x in range(16)) in forms
    forms.remove((0,)*16)
    return sorted(forms)


def kernels(y):
    for k,n,period in planes(y):
        modulus=min(period,8192)
        if modulus>4*n:
            yield k,n,modulus


def main():
    # Include the zero slope, not just those with a fractional step.
    keys,groups=j.old.source()
    data=np.ascontiguousarray(np.array([[j.node(*keys[i//4],p) for p in ps]
                       for i,ps in enumerate(groups)],dtype=np.int64).transpose(1,2,0))
    grids=[]
    for y in orientations():
        seq=[]
        for k,n,modulus in kernels(y):
            l,r=j.intervals(data,k)
            seq.append(("aux",k,sum(1<<i for i,c in k),{0:modulus},n,l,r))
        cuts=j.cuts(seq,0)
        grids.append({"y":y,"count":len(seq),"caps":{w:q["cap"] for w,q in cuts.items()}})
    assert len(grids)==21
    doc=json.loads((HERE/"planes.json").read_bytes())
    previous=json.loads((ROOT/"winding-rank/congruence.json").read_bytes())
    stored=json.loads((ROOT/"winding-rank/tied.json").read_bytes())
    model=billing()
    results={}
    for W in (61,2):
        best=[max(g["caps"][W][i] for g in grids) for i in range(1440)]
        first=doc["summary"][str(W)]
        paired={}
        for i,(g,w) in enumerate(keys):
            small=first["up_to_18"]["losses"][i]
            mid=(64-sum(best[i*4:i*4+4]))<<14
            if W==61:
                left=previous["tests"]["8192"]["caps"][i]
                right=previous["tests"]["4096"]["caps"][i]
                larger=[(1<<20)-sum(q[0] for q in points) for points in (left,right)]
            else:
                larger=[(1<<20)-sum(stored["tests"][f"2/{m}"]["caps"][i]) for m in (8192,4096)]
            s19=max(larger[0],mid)
            paired[g,w]=[small,s19,larger[1],min(small,s19,larger[1])]
        scores={}
        for k,tag in enumerate(("small","19","large","best")):
            loss={u:v[k] for u,v in paired.items()}
            scores[tag]={"loss":sum(x*(1+(g==4)) for (g,w),x in loss.items()),"ratio":model(loss)}
        results[W]={"cap":best,"counts":list(paired.values()),"scores":scores}
        print(W,[(t,s["loss"],s["ratio"]["8K"][6]) for t,s in scores.items()],flush=True)
    save("bridge.json",{"script":sha("bridge.py"),"first":sha("planes.json"),"grids":grids,"results":results})


if __name__=="__main__":
    main()
