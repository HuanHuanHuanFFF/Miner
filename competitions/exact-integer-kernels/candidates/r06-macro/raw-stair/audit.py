"""Independent interval replay and counterfactual with ordinary endpoint derivatives."""
from decimal import Decimal,localcontext
from fractions import Fraction as F
import gzip
import json
from pathlib import Path
import struct
from bank import HERE,S,M,FN,K,sha,dump,stamp


def reference(g,x):
    a=x.exp()
    def y(z):
        if g==0: return z
        if g==1: return 1/z
        if g==2: return 1-1/(1+z)
        if g==3: return 1/(1+z)
        return 1-2/(1+z*z)
    return sorted((y(F(a.next_minus())),y(F(a.next_plus()))))


def controls():
    data=(HERE/"bank.bin").read_bytes()
    assert sha(data)==json.loads((HERE/"bank.json").read_bytes())["sha256"]
    buf=list(struct.iter_unpack("<iI",data))
    report=[]
    with localcontext() as ctx:
        ctx.prec=70
        for g in range(5):
            failed=active=0
            peak=F()
            example=None
            for i in range(128):
                a,b=buf[g*129+i]
                c=buf[g*129+i+1][0]
                nodes=[reference(g,Decimal(1)+Decimal(64*i+k)/8192) for k in range(65)]
                lo=min(nodes[0][0],nodes[-1][0])
                hi=max(nodes[0][1],nodes[-1][1])
                e=next(n for n in range(-8,9) if F(2)**n<=lo<F(2)**(n+1))
                if b==0:
                    assert hi>F(2)**(e+1)
                    continue
                assert hi<F(2)**(e+1)
                active+=1
                norm=1<<(31-e)
                def ordinary(pair):
                    y=pair[0]
                    sign=-1 if g in (1,3) else 1
                    first=y if g<2 else y-y*y if g<4 else 1-y*y
                    return round(sign*first*norm/128)
                a0,c0=map(ordinary,(nodes[0],nodes[-1]))
                lower=[]
                upper=[]
                for j,(y,z) in enumerate(nodes):
                    u=F(j,64)
                    target=256*((126+e)*M-K[g])
                    v=b-145+a*u+(c-a)*u*u/2
                    peak=max(peak,abs(y*norm+target-v),abs(z*norm+target-v))
                    if j<64:
                        # Exact phase floors on t=1024*j, arbitrary intercept.
                        v0=a0+((c0-a0)*j//128)
                        lower.append(y*norm+target-v0*j//64)
                        upper.append(z*norm+target-v0*j//64)
                gap=max(lower)-min(upper)
                if gap>32:
                    failed+=1
                    if not example:
                        example=[i,lower.index(max(lower))*1024,upper.index(min(upper))*1024,
                                 float(gap)]
            report.append({"g":g,"active":active,"ordinary_cannot_meet_16_tick_radius":failed,
                           "first_example_row_t_t_gap":example,"nodal_pre_floor_peak":float(peak)})
    return report


def finite():
    b=(HERE/"bank.bin").read_bytes()
    table=list(struct.iter_unpack("<iI",b))
    n=0
    for f,w,ref,paired,negative in struct.iter_unpack("<5I",gzip.decompress((HERE/"host.u32le.gz").read_bytes())):
        if (w>>23)&255!=127:
            assert paired==negative==0
            continue
        g=min(4,2*f+(w>>31))
        k=g*129+(w>>16)%128
        a,B=table[k]
        c=table[k+1][0]
        t=w%65536
        p=B+((a+((c-a)*t//131072))*t//65536)
        q=1 if B==0 or not p&224 else K[g]+p//256+(S if w&S and f==2 else 0)
        assert q==paired and negative==(q if w&S else 0) and (q==1 or q==ref)
        n+=1
    return n


def main():
    start=stamp()
    rep=controls()
    n=finite()
    print(start,stamp(),rep,n)
    dump("audit.json",{"start":start,"finish":stamp(),"driver":sha(Path(__file__).read_bytes()),
          "source":{p:sha((HERE/p).read_bytes()) for p in ("bank.bin","host.u32le.gz","bank.py")},
          "independent_natural_eval":n,"charts":rep})


if __name__=="__main__":
    main()
