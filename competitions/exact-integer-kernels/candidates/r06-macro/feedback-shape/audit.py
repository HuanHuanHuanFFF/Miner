"""Reject a proposed cap+1 directly using its implied lag; no rounded roots."""
import bound as b
from fractions import Fraction as F

def reject(n,v,V,K,s,cap):
    target=cap+1
    if target>n:
        return False
    B=1<<s
    T=(1<<32)//B
    for lag in (1,2,4,8,16,32):
        if lag*T>=target:
            break
        upper=min(n-1,(lag*(n-1)*T)//(target-lag*T),(B+60)//v)
        if upper<lag:
            return True
        for d in {lag,upper}:
            # Multiply the optimized bound by B*d to avoid any roots.
            rem=(target-1-3*d)*B*d-n*(V*d+122)
            if rem<=0 or rem**2<=4*d*(F(2*B,K)+n)*61*(3*B*d+n*V):
                break
        else:
            return True
    raise AssertionError((n,s,cap))

def main():
    raw=(b.HERE/"bound.json").read_bytes()
    data=b.json.loads(raw)
    assert b.sha((b.HERE/"bound.py").read_bytes())==data["script"]
    checked=cuts=0
    for g,w,parts in b.pieces():
        row=data["rows"][72*g+(w-122*(1<<23))//b.N]
        assert row[:2]==[g,w]
        for s,total in enumerate(row[2],15):
            caps=[b.fixed(*p,s) for p in parts]
            assert sum(caps)==total
            for p,c in zip(parts,caps):
                cuts+=reject(*p,s,c)
                checked+=1
    old=b.load("joint-moment/joint.json")["cases"]["29"]["61"]["cap"]
    for i,row in enumerate(data["rows"]):
        assert row[3]==sum((16-a)*16384 for a in old[4*i:4*i+4])
    for k in ("large","hybrid"):
        loss=sum((1+(g==4))*min(b.N-max(c),l if k=="hybrid" else b.N) for g,w,c,l in data["rows"])
        assert loss==data[k]["miss"]
    out={"checked":checked,"strict":cuts,"source":b.sha(raw),"audit":b.sha(b.Path(__file__).read_bytes())}
    print(out)
    data=(b.json.dumps(out,indent=1)+"\n").encode()
    f=b.HERE/"audit.json"
    if "--emit" in b.sys.argv:
        f.write_bytes(data)
    else:
        assert data==f.read_bytes()

if __name__=="__main__":
    main()
