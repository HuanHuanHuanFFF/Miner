"""Half the rows with fractional curvature. Called from phase-span as python -B carry/lift.py."""
from pathlib import Path
from fractions import Fraction as F
import gzip
import json
import struct
import sys
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
TOP=HERE.parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(TOP))
import build as p
import native
import price
from build import sha,stamp,FN,D,M,S

N=1<<17
m=N//2


def cell(f,j):
    z=j*N+m
    x,a0,b0,e=p.ordinate(f,p.word(f,z))
    l=p.ordinate(f,p.word(f,j*N))
    r=p.ordinate(f,p.word(f,j*N+N-1))
    assert l[3]==r[3]==e
    E=(-1,-2,e)[f]
    if min(l[1],r[1])<F(2)**E:
        assert f==2
        return (0,0),{"status":"seam"}
    assert max(l[2],r[2])<F(2)**(E+1)
    y=(a0+b0)/2
    dx=F(2)**(e-23)
    scale=1<<(31-E)
    k=(3,3,2)[f]
    q=1<<k
    bits=(9,9,7)[f]
    radius=(8,8,16)[f]
    # Taylor in v=(z-zmid)/m. The ordinate increases with z.
    T0=scale*(x-y if f==2 else y)-(0 if f==2 else S)
    d1=(y,y*(1-y),y*y)[f]
    d2=(y,y*(1-y)*(1-2*y),2*y*(1-y*y))[f]
    d3=(y,y*(1-y)*(1-6*y*(1-y)),2*(1-y*y)*(1-3*y*y))[f]
    h=m*dx
    T1,T2,T3=scale*d1*h,scale*d2*h*h/2,scale*d3*h**3/6
    a=round(T2*q*D/m**2)
    assert 0<=a<(1<<bits)
    last=a*(z+m-1)
    if last>=2*S:
        return (0,0),{"status":"wrap","a":a,"last":last}
    eta=F(q-1,2*q)
    ideal=(T1+3*T3/4)*D/m-F(a*z,q)
    # Continuous centered surrogate for floor(a*z/q) has intercept -eta.
    B=ideal+eta-F(a*z,q)
    b=a+round((B-a)/(1<<bits))*(1<<bits)
    assert b%(1<<bits)==a
    L=b+a*z//q
    low,high=(-S,S) if f==2 else (0,2*S)
    if not (low<=b+a*(z-m)//q and b+last//q<high):
        return (0,0),{"status":"range","a":a,"L":L}
    for xe,lo,hi,_ in (l,r):
        bot,top=(xe-hi,xe-lo) if f==2 else (lo,hi)
        off=0 if f==2 else -S
        assert 0<scale*bot+off and scale*top+off<2*S-161
    gap=T2-F(a*m*m,q*D)
    ideal_d=T0-F(z,D)*(L-eta)+gap/2+128+radius+F(1,2)
    d=round(ideal_d)
    fourth=(F(1),F(2),F(16))[f]
    error=(abs(d-ideal_d)+F(1,2)+abs(gap)/2+abs(L-eta-ideal)*F(m,D)+
           abs(T3)/4+scale*fourth*h**4/24+eta*F(z+m,D)+scale*(b0-a0)*4)
    rec={"a":a,"L":L,"last":last,"error":float(error),"status":"ok" if error<radius else "loss"}
    return ((b%(2*S),d%(2*S)) if error<radius else (0,0)),rec


def replace(text,old,new):
    assert text.count(old)==1,old
    return text.replace(old,new)


def c_source(rows):
    base=(TOP/"core.c").read_text(encoding="utf-8")
    base=replace(base,"(f<<9)+(z>>16)","(f<<8)+(z>>17)")
    base=replace(base,"(r->b&63u)*z","(((r->b&(f==2u?127u:511u))*z)>>(f==2u?2:3))")
    base=replace(base,"p&224u","p&(f==2u?224u:240u)")
    (HERE/"core.c").write_bytes(base.encode())
    bank="static const struct pair bank[768]={\n"+",\n".join("{%du,%du}"%x for x in rows)+"};"
    return replace(base,"/* TABLE */",bank).encode()+native.BODY


def llvm():
    template=(TOP/"target.py").read_text(encoding="utf-8")
    body=replace(template,"512*f","256*f")
    body=replace(body,"rs(z,16)","rs(z,17)")
    body=replace(body,"mul(mask(b,63),z)","rs(mul(mask(b,127 if f==2 else 511),z),2 if f==2 else 3)")
    body=replace(body,"mask(p,224)","mask(p,224 if f==2 else 240)")
    body=replace(body,"def ir(tgt,table):","HERE=Path(__file__).resolve().parent\n"
                 "def dump(n,obj):\n    (HERE/n).write_bytes((json.dumps(obj,indent=2)+'\\n').encode())\n\n"
                 "def ir(tgt,table):")
    path=HERE/"emit.py"
    path.write_bytes(body.encode())
    scope={"__file__":str(path),"__name__":"emit"}
    exec(compile(body,str(path),"exec"),scope)
    scope["main"]()


def dump(n,obj):
    (HERE/n).write_bytes((json.dumps(obj,indent=2)+"\n").encode())


def main():
    started=stamp()
    bank=[]
    records=[]
    for f,name in enumerate(FN):
        for i in range(4):
            cases=[]
            for j in range(i*64,(i+1)*64):
                bd,v=cell(f,j)
                bank.append(bd)
                cases.append(v)
            records.extend(cases)
            ok=[r for r in cases if r["status"]=="ok"]
            print(name,i,len(ok),max(r["error"] for r in ok),max(r["last"] for r in ok),
                  {r["status"] for r in cases})
    buf=b"".join(struct.pack("<II",*v) for v in bank)
    (HERE/"bank.bin").write_bytes(buf)
    dump("design.json",{"start":started,"finish":stamp(),"driver":sha(Path(__file__).read_bytes()),
        "table":sha(buf),"plan":sha((HERE/"PLAN.md").read_bytes()),
        "source":{n:sha((TOP/n).read_bytes()) for n in
             ("build.py","native.py","target.py","core.c","price.py")},"cases":records})
    src=c_source(bank)
    (HERE/"generated.c").write_bytes(src)
    old,_,pins=p.host.history()
    with TemporaryDirectory(dir=HERE) as tmp:
        rows,counts,opts=native.check(Path(tmp),src,old)
    (HERE/"host.u32le.gz").write_bytes(gzip.compress(b"".join(struct.pack("<4I",*r) for r in rows),mtime=0))
    dump("host.json",{"start":started,"finish":stamp(),"columns":["f","w","ref","probe"],"grid":len(rows),
        "files":{n:sha((HERE/n).read_bytes()) for n in
         ("bank.bin","design.json","lift.py","generated.c","core.c","host.u32le.gz")},
        "kit":p.host.PINS,"helpers":p.PINS,"developer":pins,**opts,"sweep":3*D,
        "fallback_calls":sum(r[3]<2 for r in rows),"hits_per_stratum":counts})
    llvm()
    price.evaluate(HERE,"carry/price.json")


if __name__=="__main__":
    main()
