"""Rebuild the cross-quarter obstruction by classifying 64 direct integer steps."""
from fractions import Fraction as F
import json
from planes import ROOT,HERE,sha,save


def physical(h,atlas):
    # Compute 64 consecutive integer function values. Compare *second*
    # differences so neither the intercept nor the integral slope matters.
    def shape(v):
        a=tuple(x-2*y+z for x,y,z in zip(v,v[1:],v[2:]))
        return min(a,tuple(-x for x in a))
    curves={shape(y):r for y,r in atlas}
    assert len(curves)==len(atlas)
    zero=shape([0]*16)
    curves[zero]=curves[shape([k//2 for k in range(16)])]
    combos=set()
    for slope in range(4*h):
        for off in range(4*h):
            outputs=[(slope*i+off)//(4*h) for i in range(64)]
            combos.add(tuple(shape(outputs[j::4]) for j in range(4)))
    totals=[64]*360
    for item in combos:
        points=[curves[k][j::4] for j,k in enumerate(item)]
        for i,parts in enumerate(zip(*points)):
            totals[i]=min(totals[i],64-sum(parts))
    return [v<<14 for v in totals]


def main():
    def load(d):
        return json.loads((HERE/(d+".json")).read_bytes())
    a,b,c=map(load,("planes","bridge","couple"))
    assert c["driver"]==sha("couple.py") and c["audit"]==sha("check.json")
    assert b["first"]==sha("planes.json")
    result={}
    for mode,v in c["summary"].items():
        small=[([i//2 for i in range(16)],a["grids"]["2/0"]["cuts"][mode]["cap"])]
        small.extend(([(i+r)//4 for i in range(16)],a["grids"][f"4/{r}"]["cuts"][mode]["cap"])
                     for r in range(4))
        large=[(row["y"],row["caps"][mode]) for row in b["grids"]]
        cols=[physical(h,grid) for h,grid in ((4,small),(8,large))]
        assert all(sum(q)>=0 for q in cols)
        n=0
        delta=0
        for i,(x,y,combined) in enumerate(v["caps_loss"]):
            lo,mid,high,prev=b["results"][mode]["counts"][i]
            assert (x,y)==(cols[0][i],cols[1][i])
            assert combined==min(max(x,lo),max(y,mid),high)
            copies=1+(i>=288)
            n+=copies*combined
            delta+=copies*(combined-prev)
        assert n==v["loss"]
        result[mode]=[n,delta]
    exact=F(73728**2,84496*86036)**30
    lanes=c["summary"]["61"]["lanes"]
    for i,k in enumerate((11,6,1)):
        for name,x,y,z,w in lanes:
            exact*=F(y[i]+5*z[i]+w[i],x[i])**k
    assert exact>F(9,10)**120
    print(result,float(exact)**(1/120))
    save("pressure.json",{"script":sha("pressure.py"),"input":sha("couple.json"),"grids":2,
                          "families":16**2+32**2,"result":result,"ratio":float(exact)**(1/120)})


if __name__=="__main__":
    main()
