"""Historical same-word cost of the measured coordinate producer."""
from fractions import Fraction as F
import rail as r

S=1<<64
OLD=(18960,20500)
def profile():
    info=r.json.loads((r.HERE/"result.json").read_bytes())
    assert info["driver"]==r.sha((r.HERE/"rail.py").read_bytes())
    dev=r.t.history()
    raw=(r.HERE/"fees.u8").read_bytes()
    assert r.sha(raw)==info["dev_trace"]
    sizes=[sum(info["targets"][f+"/"+arch]["alloc"] for f in r.FN) for arch in r.ARCH]
    it=iter(raw)
    cells={}
    for f in r.FN:
        for j,arch in enumerate(r.ARCH):
            lane=[[0]*6 for _ in range(3)]
            for w in sorted(dev[f]):
                tag,_=r.mode(f,w)
                old=dev[f][w][1+j]
                test=next(it)
                for g,weight in enumerate(r.t.weights.weight(w,f)):
                    c=lane[g]
                    u=round(S*weight)
                    c[0]+=old*u
                    c[1]+=test*u
                    if tag=="active":
                        c[2]+=u
                        c[3]+=(1+old)*u
                    if tag=="guard":
                        c[4]+=u
                        c[5]+=(1+old)*u
            cells[f+"/"+arch]=lane
    assert next(it,None) is None
    return sizes,cells

def ratio(cells,sizes,extra=0,miss=0,guard=True):
    x=F(1)
    for (_,lane) in cells.items():
        for (old,probe,work,slow,_,guarded),e in zip(lane,(11,6,1)):
            x*=F(probe+extra*work+miss*slow+guard*guarded,old)**e
    for a,b in zip(sizes,OLD):
        x*=F(65536+a,65536+b)**30
    return float(x)**(1/120),x<=F(9,10)**120

def main():
    sizes,cells=profile()
    result={"driver":r.sha(r.Path(__file__).read_bytes()),
            "source":r.sha((r.HERE/"result.json").read_bytes()),
            "old":OLD,"probe":sizes,"cells":cells,
            "order":["prior","probe","active","active_transfer_plus_old","guard","guard_transfer_plus_old"]}
    cases={"probe":sizes,"total8":[8192]*2,"zero":[0,0],"plus_old":[a+b for a,b in zip(OLD,sizes)]}
    for name,ss in cases.items():
        charges={str(k):ratio(cells,ss,extra=k)[0] for k in (0,1,3,6,8,10)}
        charges["perfect"]=ratio(cells,ss,guard=False)[0]
        charges["all_old"]=ratio(cells,ss,miss=1)[0]
        lo,hi=-16000,32000
        assert ratio(cells,ss,extra=F(lo,1000))[1] and not ratio(cells,ss,extra=F(hi,1000))[1]
        while hi-lo>1:
            mid=(lo+hi)//2
            if ratio(cells,ss,extra=F(mid,1000))[1]:
                lo=mid
            else:
                hi=mid
        charges["max_extra_milli"]=lo
        result[name]=charges
        print(name,charges)
    print("prefix means:",{k:[round(x[1]/S,3) for x in a] for k,a in cells.items()})
    r.save("price.json",(r.json.dumps(result,indent=1)+"\n").encode())

if __name__=="__main__":
    main()
