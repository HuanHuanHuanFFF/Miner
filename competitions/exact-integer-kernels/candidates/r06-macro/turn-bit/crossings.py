"""Handle rational changes of order *inside* unit slope intervals."""
from fractions import Fraction as F
import json
import struct
import sys
from order import ct,np,run,decode,HERE,P,W,U,R


def split(xs,k,a,m):
    cut={F(a),F(a+1)}
    for i,(x,_,p) in enumerate(xs):
        for u,_,q in xs[:i]:
            dx=x-u
            rise=((q-p)<<k)-a*dx
            h=rise%R
            if 0<h<dx:
                cut.add(a+F(h,dx))
    points=sorted(cut)
    for left,right in zip(points,points[1:]):
        mid=(left+right)/2
        order=sorted(range(len(xs)),key=lambda i:(mid*xs[i][0]+(xs[i][2]<<k))%R)
        ids=[]
        for j in order:
            if not ids or xs[j][1]!=xs[ids[-1]][1]:
                ids.append(j)
            if len(ids)==m:
                break
        assert len(ids)==m,(k,left,right,len(ids))
        yield left,right,ids


def verify(xs,k,need,raw):
    end=0
    refined=[]
    total=0
    def check(a,b,ids):
        assert 0<=a<b<=R and len(set(ids))==need
        # Check with common denominators separately at both endpoints.
        left=right=0
        for i,j in zip(ids,ids[1:]+ids[:1]):
            assert xs[i][1]!=xs[j][1]
            dx=xs[j][0]-xs[i][0]
            origin=(xs[j][2]-xs[i][2])<<k
            period=(origin+a*dx)//R
            if dx<0 and (origin+a*dx)%R==0:
                period-=1
            l=origin+a*dx-period*R
            r=origin+b*dx-period*R
            assert 0<=l<=R and 0<=r<=R
            left+=l
            right+=r
        assert left==right==R
    for a,b,*ids in struct.iter_unpack("<"+"I"*(need+2),raw):
        assert a==end
        if ids[0]==R-1:
            assert a==b
            for r,s,q in split(xs,k,a,need):
                assert r==end
                check(r,s,q)
                refined.append([str(r),str(s),q])
                total+=1
                end=s
        else:
            check(a,b+1,ids)
            end=b+1
            total+=1
        assert end==b+1
    assert end==R
    return {"arcs":total,"rational":refined}


def main():
    prev=json.loads((HERE/"distant.json").read_bytes())
    assert prev["prefix"]==run.sha("order.json") and prev["driver"]==run.sha("distant.py")
    src=(HERE/"order.c").read_bytes()
    exit_code=b"s->fail=first;\n        return 0;"
    assert src.count(exit_code)==1
    src=src.replace(exit_code,b"""
        if (s->count<s->cap) {
            uint32_t *out=s->tape+(s->need+2)*s->count;
            out[0]=out[1]=(uint32_t)first;
            for (uint32_t j=0;j<s->need;j++) out[2+j]=0xffffffffu;
        }
        s->count++;
        return 1;""")
    bank=list(struct.iter_unpack("<II",(run.SRC/"carry/bank.bin").read_bytes()))
    doc=json.loads((HERE/"result.json").read_bytes())
    cases=[]
    with run.native((HERE/"replay.c").read_bytes()+b"\n"+src) as (dll,build):
        dll.second.argtypes=[U,U,W,W,P]
        dll.second.restype=U
        dll.certify.argtypes=[P,U,U,U,U,P,ct.POINTER(W)]
        dll.certify.restype=U
        cap=65536
        tape=(U*(12*cap))()
        for g,k,need,_,_,_,prior in prev["results"]:
            if prior is not None:
                continue
            w,fp,c,(z,t,p,_)=decode(dll,bank,g,133)
            h=doc["rows"][256*g+133]
            assert fp==h["truth"] and c==h["counts"]
            ix=np.concatenate((np.arange(128),np.linspace(128,len(z)-1,128,dtype=int)))
            xs=list(zip(*[list(map(int,v[ix])) for v in (z,t,p%R)]))
            pts=np.array(xs,dtype=np.uint32)
            stats=(W*3)()
            assert dll.certify(pts.ctypes.data_as(P),256,k,need,cap,tape,stats)==1
            assert stats[0]==2*stats[1]-1 and stats[1]<=cap
            raw=ct.string_at(tape,stats[1]*(need+2)*4)
            trial=verify(xs,k,need,raw)
            cases.append({"g":g,"k":k,"size":need,"tape":run.digest(raw),**trial})
            print(g,k,trial["arcs"],len(trial["rational"]),flush=True)
    assert prev["complete"]+len(cases)==99
    return {"driver":run.sha("crossings.py"),"prior":run.sha("distant.json"),"build":build,
            "trials":cases,"complete":99}


if __name__=="__main__":
    d=main()
    if "--write" in sys.argv:
        run.save("crossings.json",d)
    else:
        assert d==json.loads((HERE/"crossings.json").read_bytes())
