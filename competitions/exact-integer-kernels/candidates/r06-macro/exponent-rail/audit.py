"""Count the complete exp guard and independently check the divided-difference cuts."""
from fractions import Fraction as F
import rail as r

def complete_guard():
    misses=0
    first=None
    hit_ends=guard_ends=0
    with r.t.ref.oracle() as (exp,_,_):
        for sign in (0,1):
            for e in range(-25,-16):
                start=(sign<<31)+(e+127)*r.M
                step=1<<(-8-e-sign)
                m=r.M
                while m<2*r.M:
                    j=(m-1)//step
                    residue=128 if sign else 127
                    bad=j%256==residue
                    end=min(2*r.M-1, step*(j+1 if bad else j+(residue-j)%256))
                    assert m<=end
                    if bad:
                        misses+=end-m+1
                    for off in (m,end):
                        w=start+off-r.M
                        status,y=r.mode("exp",w)
                        assert (status=="guard")==bad
                        ref=exp(w)
                        r.t.audit.verify("exp",w,ref)
                        if bad:
                            guard_ends+=1
                            nominal=0x3f7f0000+((r.rail("exp",w)+127)>>8)
                            if nominal!=ref and not first:
                                first=[f"{i:08x}" for i in (w,nominal,ref)]
                        else:
                            hit_ends+=1
                            assert y==ref
                    m=end+1
    assert first
    return {"total":18*r.M,"guard":misses,"first_bad_without_guard":first,
            "guard_ends":guard_ends,"accepted_ends":hit_ends}

def value(f,w):
    a,b=r.t.audit.bounds(w%r.S)
    Q=r.t.audit.ONE
    def y(x):
        if f=="exp":
            return F(Q,x) if w>=r.S else F(x,Q)
        if f=="sigmoid":
            return F(Q if w>=r.S else x,Q+x)
        return F(x*x-Q*Q,x*x+Q*Q)
    return sorted((y(a),y(b)))

def floorlog(x):
    k=x.numerator.bit_length()-x.denominator.bit_length()
    return k-int(x<F(2)**k)

def minabs(a,b):
    return 0 if a*b<=0 else min(abs(a),abs(b))

def verify_witnesses():
    doc=r.json.loads((r.HERE/"window.json").read_bytes())
    assert doc["script"]==r.sha((r.HERE/"window.py").read_bytes())
    n=0
    for row in doc["rows"]:
        f=row["f"]
        prev=row["base"]
        for start,end,slot,caps in row["cells"]:
            assert start==prev and end>start
            prev=end
            assert r.rail(f,start)>>23==r.rail(f,end-1)>>23==slot
            x,_,_,y=sorted(value(f,start)+value(f,end-1))
            k=floorlog(x)
            assert k==floorlog(y)
            e=(start>>23&255)-127
            if f=="exp":
                factors=[x]*3
            elif f=="sigmoid":
                assert x>F(1,2) or y<F(1,2)
                a,b=sorted([x-x*x,y-y*y])
                u=minabs(1-2*x,1-2*y)
                factors=[a*u,a*minabs(1-6*a,1-6*b),a*u*minabs(1-12*a,1-12*b)]
            else:
                a=1-y*y
                factors=[2*x*a,2*a*minabs(1-3*x*x,1-3*y*y),8*x*a*minabs(2-3*x*x,2-3*y*y)]
            for (d,B),h in zip(doc["cases"],caps,strict=True):
                if h==end-start:
                    continue
                assert 0<h<end-start
                m=d+1
                g=h//m
                # h+1 accepted would require m+1 nodes with pairwise gaps
                # at least g times the corresponding index difference.
                assert factors[d-1]*(g*F(2)**(e-23))**m > (B+1)*F(2)**(m+k-23)
                n+=1
        assert prev==row["base"]+r.M
    return n

def main():
    d={"micro":complete_guard(),"strict_checks":verify_witnesses(),
       "script":r.sha(r.Path(__file__).read_bytes()),
       "window":r.sha((r.HERE/"window.json").read_bytes())}
    print(d)
    r.save("audit.json",(r.json.dumps(d,indent=1)+"\n").encode())

if __name__=="__main__":
    main()
