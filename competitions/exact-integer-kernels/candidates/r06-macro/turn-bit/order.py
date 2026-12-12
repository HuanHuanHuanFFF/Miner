"""Arbitrary rotation and threshold: find and verify an alternating subset."""
import ctypes as ct
import json
import struct
import sys
from audit import run,HERE,S,M,U,W,P,decode,np,R


def validate(t,xs,k,need):
    # Verify both endpoint lifts at once. Each nonnegative gap is
    # affine; its two endpoint values differ by (b-a)*dx exactly.
    start=0
    used=set()
    for row in struct.iter_unpack("<"+"I"*(2+need),t):
        a,r,*ids=row
        b=r+1
        assert a==start and b>a and len(set(ids))==need
        start=b
        left=right=0
        for i,j in zip(ids,ids[1:]+ids[:1]):
            assert xs[i][1]!=xs[j][1]
            dx=xs[j][0]-xs[i][0]
            d=(xs[j][2]-xs[i][2])<<k
            y=(d+a*dx)%R
            if not y and dx<0:
                y=R
            z=y+(b-a)*dx
            assert 0<=z<=R
            left+=y
            right+=z
        assert left==right==R
        used.update(ids)
    assert start==R
    return len(used)


def main():
    au=json.loads((HERE/"audit.json").read_bytes())
    assert au["audit"]==run.sha("audit.py") and au["result"]==run.sha("result.json")
    records=json.loads((HERE/"result.json").read_bytes())
    bank=list(struct.iter_unpack("<II",(run.SRC/"carry/bank.bin").read_bytes()))
    trials=[]
    with run.native(b"\n".join((HERE/n).read_bytes() for n in ("replay.c","order.c"))) as (dll,build):
        dll.second.argtypes=[U,U,W,W,P]
        dll.second.restype=U
        dll.certify.argtypes=[P,U,U,U,U,P,ct.POINTER(W)]
        dll.certify.restype=U
        for g in range(3):
            w,fp,c,(z,t,p,_)=decode(dll,bank,g,133)
            h=records["rows"][256*g+133]
            assert fp==h["truth"] and c==h["counts"]
            xs=list(zip(*[list(map(int,v[:256])) for v in (z,t,p%R)]))
            pts=np.array(xs,dtype=np.uint32)
            app=pts.ctypes.data_as(P)
            cap=1<<16
            tape=(U*(12*cap))()
            cases=[(0,10),(32,10)]+[(k,4) for k in range(1,32)]
            for k,need in cases:
                stats=(W*3)()
                ok=dll.certify(app,256,k,need,cap,tape,stats)
                nodes,leaves,failed=stats
                if not ok:
                    print("open",g,k,need,failed,flush=True)
                    trials.append([g,k,need,nodes,leaves,failed,None])
                    continue
                assert leaves<=cap and nodes==leaves*2-1
                raw=ct.string_at(tape,leaves*(2+need)*4)
                count=validate(raw,xs,k,need)
                trials.append([g,k,need,nodes,leaves,count,run.digest(raw)])
            print(g,len(cases),sum(r[4] for r in trials if r[0]==g),flush=True)
    return {"driver":run.sha("order.py"),"c":run.sha("order.c"),"plan":run.sha("ORDER.md"),
            "build":build,"previous":run.sha("audit.json"),
            "columns":"g lift alternating vertices nodes leaves distinct (or first unresolved slope) tape SHA",
            "complete":sum(r[-1] is not None for r in trials),"results":trials}


if __name__=="__main__":
    d=main()
    if "--write" in sys.argv:
        run.save("order.json",d)
    else:
        assert d==json.loads((HERE/"order.json").read_bytes())
    print(d["complete"])
