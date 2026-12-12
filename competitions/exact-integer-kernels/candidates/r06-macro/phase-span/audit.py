"""Verify the expanded rows from serialized b,d without trusting generated derivatives."""
from decimal import Decimal,localcontext
from fractions import Fraction as F
import gzip
import json
from pathlib import Path
import struct
from build import HERE,S,M,D,LO,FN,K,word,sha,stamp,dump


def point(f,z):
    w=word(f,z)
    e=w//M-383
    x=F(M+w%M)*(F(2)**(e-23))
    v=(Decimal(x.numerator)/x.denominator).exp()
    def project(t):
        if f==0: return 1/t
        if f==1: return 1/(1+t)
        return 1-2/(1+t*t)
    a,b=sorted((project(F(v.next_minus())),project(F(v.next_plus()))))
    E=(-1,-2,e)[f]
    k=1<<(31-E)
    low,high=((x-b)*k,(x-a)*k) if f==2 else (a*k-S,b*k-S)
    return low,high,a,b,e,E


def check(path,version):
    files={n:(path/n).read_bytes() for n in
          ("design.json","bank.bin","host.json","host.u32le.gz","target.json","target.u32le.gz","price.json")}
    host=json.loads(files["host.json"])
    tar=json.loads(files["target.json"])
    assert all(sha((path/n).read_bytes())==v for n,v in host["files"].items())
    assert tar["host"]==sha(files["host.json"]) and tar["trace"]==sha(files["target.u32le.gz"])
    assert sha(files["bank.bin"])==json.loads(files["design.json"])["table"]
    rec=list(struct.iter_unpack("<II",files["bank.bin"]))
    n=65536 if version==1 else 131072
    report={}
    for f,name in enumerate(FN):
        q=1 if version==1 else (8,8,4)[f]
        mask=63 if version==1 else (511,511,127)[f]
        guard=16 if version==1 or f==2 else 8
        peak=0.
        active=0
        for j in range(D//n):
            z=j*n
            b,d=rec[(D//n)*f+j]
            a=b&mask
            assert a*(z+n-1)<2*S
            l=point(f,z)
            r=point(f,z+n-1)
            e,E=l[-2:]
            lo,hi=min(l[2],r[2]),max(l[3],r[3])
            if not (b or d):
                assert f==2 and lo<F(2)**E<hi
                continue
            assert F(2)**E<lo<hi<F(2)**(E+1)
            assert min(l[0],r[0])>0 and max(l[1],r[1])+161<2*S
            active+=1
            signed=S if f==2 else 0
            bias=(b+a*z//q+signed)%(2*S)-signed-a*z//q
            assert -signed<=bias+a*z//q<=bias+a*(z+n-1)//q<2*S-signed
            # Approximate the staircase floor by a centered affine line, keep
            # explicit absolute bounds for both rounding errors.
            eta=F(q-1,2*q)
            def real(i):
                return d+F(i,D)*(bias+F(a*i,q)-eta)
            shift=round((l[0]+128+guard+F(1,2)-real(z))/(2*S))*(2*S)
            worst=F(0)
            for u in range(65):
                i=z+min(n-1,u*(n//64))
                p=real(i)+shift-128-guard-F(1,2)
                p0,p1=point(f,i)[:2]
                worst=max(worst,abs(p-p0),abs(p-p1))
            # Difference to the quadratic surrogate, derivative in y <= 4.
            y=(lo+hi)/2
            d2=(y,y-3*y*y+2*y**3,2*y-2*y**3)[f]
            scale=F(2)**(2*e-E-15)
            curvature=abs(scale*d2-F(2*a,D*q))+2*(hi-lo)*scale
            err=worst+curvature*(n//64)**2/8+eta*F(z+n,D)+F(1,2)
            assert err<guard,(version,name,j,float(err))
            peak=max(peak,float(err))
        report[name]={"peak":peak,"active":active,"natural_hits":sum(host["hits_per_stratum"][name])}
    checked=0
    for f,w,y,a in struct.iter_unpack("<4I",gzip.decompress(files["host.u32le.gz"])):
        z=w-LO[f] if f==2 else LO[f]+D-1-w
        if not 0<=z<D:
            assert not a
            continue
        q=1 if version==1 else (8,8,4)[f]
        mask=63 if version==1 else (511,511,127)[f]
        guard=16 if version==1 or f==2 else 8
        b,d=rec[(D//n)*f+z//n]
        sign=S if f==2 else 0
        L=(b+(b&mask)*z//q+sign)%(2*S)-sign
        v=(d+L*z//D)%(2*S)
        raw=w-v//256 if f==2 else K[f]+v//256
        assert a==(raw if v%256>=2*guard else 1)
        assert a==1 or a==y
        checked+=1
    return {"sha256":{n:sha(b) for n,b in files.items()},"rows":len(rec),"subintervals":64,
            "charts":report,"inside_oracle":checked}


def main():
    start=stamp()
    with localcontext() as ctx:
        ctx.prec=72
        v1=check(HERE,1)
        v2=check(HERE/"carry",2)
    initial=json.loads((HERE/"carry/initial/target.json").read_bytes())
    linked=json.loads((HERE/"carry/target.json").read_bytes())
    assert initial["trace"]==linked["trace"] and initial["cases"]==linked["cases"]
    dump("audit.json",{"start":start,"finish":stamp(),"v1":v1,"v2":v2,
         "driver":sha(Path(__file__).read_bytes()),"initial_cases_and_trace_equal":True})
    print(start,stamp(),v1["charts"],v2["charts"])


if __name__=="__main__":
    main()
