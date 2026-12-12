"""Supply long-range witnesses exactly where the prefix order was insufficient."""
import json
import sys
import struct
from order import ct,np,run,decode,HERE,P,W,U,R,validate


def main():
    prior=json.loads((HERE/"order.json").read_bytes())
    assert prior["driver"]==run.sha("order.py") and prior["c"]==run.sha("order.c")
    bank=list(struct.iter_unpack("<II",(run.SRC/"carry/bank.bin").read_bytes()))
    doc=json.loads((HERE/"result.json").read_bytes())
    trials=[]
    with run.native(b"\n".join((HERE/n).read_bytes() for n in ("replay.c","order.c"))) as (dll,build):
        assert build==prior["build"]
        dll.second.argtypes=[U,U,W,W,P]
        dll.second.restype=U
        dll.certify.argtypes=[P,U,U,U,U,P,ct.POINTER(W)]
        dll.certify.restype=U
        for g in range(3):
            w,fp,c,(z,t,p,_)=decode(dll,bank,g,133)
            h=doc["rows"][256*g+133]
            assert fp==h["truth"] and c==h["counts"]
            # Early subtrees need local samples. The far half of this budget
            # intersects distinct curvature phases rather than more neighbors.
            ids=np.concatenate((np.arange(128),np.linspace(128,len(z)-1,128,dtype=int)))
            xs=list(zip(*[list(map(int,v[ids])) for v in (z,t,p%R)]))
            pts=np.array(xs,dtype=np.uint32)
            app=pts.ctypes.data_as(P)
            cap=1<<16
            tape=(U*(12*cap))()
            for a,k,need,_,_,_,digest in prior["results"]:
                if g!=a or digest is not None:
                    continue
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
    return {"driver":run.sha("distant.py"),"prefix":run.sha("order.json"),
            "complete":prior["complete"]+sum(r[-1] is not None for r in trials),"results":trials}


if __name__=="__main__":
    d=main()
    if "--write" in sys.argv:
        run.save("distant.json",d)
    else:
        assert d==json.loads((HERE/"distant.json").read_bytes())
    print(d["complete"],sum(r[4] for r in d["results"]))
