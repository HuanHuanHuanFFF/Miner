"""Continuous polynomial per physical prefix: upper bound the number of correct hits."""
from fractions import Fraction as F
from math import prod
import rail as r
s=r.util.spec_from_file_location("rail_price",r.HERE/"price.py")
price=r.util.module_from_spec(s)
s.loader.exec_module(price)

geo=r.sys.modules["screen"]
N=1<<23
CAPS="dc95fc43e366ab00bcaa00b4f19bd06d4657ece24f4adf7647b907489919bcb1"

def away(a,b):
    assert a<=b
    return max(a,-b,0)

def derivative(f,x,y):
    """Lower bounds on |D^2|, |D^3|, |D^4| at every value in [x,y]."""
    assert 0<x<=y
    if f=="exp":
        return x,x,x
    assert y<1
    if f=="sigmoid":
        a=min(x*(1-x),y*(1-y))
        b=max(x*(1-x),y*(1-y)) if y<=F(1,2) or x>=F(1,2) else F(1,4)
        c=away(1-2*y,1-2*x)
        return a*c,a*away(1-6*b,1-6*a),a*c*away(1-12*b,1-12*a)
    a=1-y*y
    return 2*x*a,2*a*away(1-3*y*y,1-3*x*x),8*x*a*away(2-3*y*y,2-3*x*x)

def capacity(lo,d,n,B):
    m=d+1
    # m = order of derivative. With h hits one can select m+1 points
    # spaced >=floor((h-1)/m). At radius R=B+1 each divided difference
    # gives lo * spacing^m <= R * 2^m.
    A=(B+1)*(1<<m)*lo.denominator
    b=lo.numerator
    i,j=0,n
    while j-i>1:
        g=(i+j)//2
        if (g**m)*b<=A:
            i=g
        else:
            j=g
    keep=min(n,m*(i+1))
    if keep<n:
        assert lo*((keep//m)**m)>((B+1)<<m)
    return keep

CASES=((1,0),(2,0),(3,0),(3,127))
def split(row):
    f,base=row["f"],int(row["base"],16)
    orient=-1 if base>=r.S and f!="tanh" else 1
    e=(base%r.S>>23)-127
    scale=1<<((e-r.SPAN[f][0])%4)
    result=[]
    for sub in row["parts"]:
        start,stop=int(sub["first"],16),int(sub["last"],16)+1
        while start<stop:
            z=r.rail(f,start)
            j=z>>23
            last=(((j+1)*N-1-z) if orient>0 else z-j*N)//scale
            end=min(stop,start+last+1)
            assert r.rail(f,end-1)==z+orient*scale*(end-start-1)
            assert r.rail(f,end-1)>>23==j
            if end<stop:
                assert r.rail(f,end)>>23!=j
            a,b,k,y0=geo.endpoint(f,start)
            c,d,h,y1=geo.endpoint(f,end-1)
            assert k==h==sub["out_exp"]
            r.t.audit.verify(f,start,y0)
            r.t.audit.verify(f,end-1,y1)
            x,y=min(a,c),max(b,d)
            dur=end-start
            floors=derivative(f,x,y)
            rates=[v*F(2)**(23-k+(e-23)*order) for order,v in enumerate(floors,2)]
            caps=[capacity(rates[d-1],d,dur,tol) for d,tol in CASES]
            result.append([start,end,j,caps])
            start=end
    assert sum(z-a for a,z,_,_ in result)==N
    return {"f":f,"base":base,"cells":result,
            "cap":[sum(row[3][i] for row in result) for i in range(len(CASES))]}

def costs(rows):
    # Free recognition on every miss, after the measured rail stage.
    size,measure=price.profile()
    dev=r.t.history()
    out={}
    for idx,(d,D) in enumerate(CASES):
        caps={(row["f"],row["base"]):row["cap"][idx] for row in rows}
        summary={"unavoidable":sum(N-k for k in caps.values())}
        for fee in (0,3,6):
            ratio=F(1)
            for f in r.FN:
                for ti,arch in enumerate(r.ARCH):
                    values=measure[f+"/"+arch]
                    for g,(old,probe,live,slow,_,extra) in enumerate(values):
                        # All active outside the central domain get the same low fee
                        # or free choice of old continuation from the rail state.
                        cost=probe+extra+slow
                        choices=r.defaultdict(list)
                        for w,(_,rv,m0) in dev[f].items():
                            if r.mode(f,w)[0]!="active":
                                continue
                            mass=round(r.t.weights.weight(w,f)[g]*price.S)
                            gain=max(0,1+(rv,m0)[ti]-fee)*mass
                            key=(f,w&-N)
                            if key not in caps:
                                cost-=gain
                            else:
                                choices[key].append(gain)
                        for key,gains in choices.items():
                            left=caps[key]
                            assert len(gains)==64
                            for gain in sorted(gains,reverse=True):
                                took=min(N//64,left)
                                cost-=F(gain*took,N//64)
                                left-=took
                            assert left==0
                        ratio*=F(cost,old)**(11,6,1)[g]
            prices={}
            for tag,sz in (("rail_only",size),("total8",[8192]*2)):
                obj=ratio*prod(F(65536+a,65536+b)**30 for a,b in zip(sz,price.OLD))
                prices[tag]=float(obj)**(1/120)
            summary[fee]=prices
        out[f"d{d}_plus_{D}"]=summary
    return out

def main():
    raw=(r.HERE.parent/"dispatch-residual/caps.json").read_bytes()
    assert r.sha(raw)==CAPS
    rows=[split(a) for a in r.json.loads(raw)["rows"]]
    assert len(rows)==54
    res={"script":r.sha(r.Path(__file__).read_bytes()),"source":CAPS,"cases":CASES,
         "fees":r.sha((r.HERE/"price.json").read_bytes()),"costs":costs(rows),
         "pieces":sum(len(a["cells"]) for a in rows),"rows":rows}
    print(res["pieces"],res["costs"])
    r.save("window.json",(r.json.dumps(res,separators=(",",":"))+"\n").encode())

if __name__=="__main__":
    main()
