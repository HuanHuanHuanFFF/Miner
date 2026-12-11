"""Tighter derivative enclosure, exact denominator lattice and nested density cuts."""
from functools import lru_cache
import gzip
from hashlib import sha256
import json
from math import gcd,lcm
from time import monotonic
from screen import HERE,N,Q,U,DX,DY,rows,sha,save,dense_cap

LEVELS = (20,23,27,33,37,41,44,49,53,57,61,65,72,80,88,96,104,112,120,128)


def active(n,k,K,s,h):
    D = 127//(h-1)
    R = lcm(*range(1,D+1))
    L,W = 1<<s,Q>>s
    if n<2 or W*U <= D*(2*U+127*(2*U+127*K)):
        return None
    delta = (2*U+h-2)//(h-1)+127*K
    rad = U+max(0,65-h)*delta+(127*127*K+7)//8
    x,y = DX*(n-1),255*DY
    cap = (K*x*y+4*rad)*U+L*(K*x+2*delta)*(K*y+2*delta)
    if R*R*cap >= W*gcd(R,Q)*U*U:
        return None
    best = [0]
    for step in range(1,n):
        x = DX*step
        if best[0] >= (n-step)*256:
            break
        denom = k*x*U-L*(K*x+2*delta)*K
        if denom<=0:
            continue
        v = (4*rad*U+2*L*(K*x+2*delta)*delta)//(DY*denom)+1
        if v>=256:
            continue
        hole = n*256-dense_cap(n,step,v)
        if hole>best[0]:
            best = [hole,step,v]
    return best if best[0] else None


def layered(part,src,s,f,e,stats):
    base,first,n,_ = part
    a = (1 if f=="tanh" else 0)
    sh = 23-e-a
    # Include the one-Q128-unit slack beneath the minimum derivative.
    b = src["rate_floor_q128"]+1+src["spread_upper_q128"]
    K = min(U>>(22-2*e-a),(b+(1<<sh)-1)>>sh)
    k = src["k_floor_q128"]
    assert 0<k<=K
    if n<2 or not 0<base:
        return base
    peak = total = 0
    for h,z in zip(LEVELS,LEVELS[1:]+(129,)):
        witness = active(n,k,K,s,h)
        if witness and witness[0]>peak:
            peak = witness[0]
            stats.append([h,*witness])
        total += peak*(z-h)
    return min(base,src["n"]-total)


def run():
    start = monotonic()
    parent = json.loads((HERE/"screen.json").read_bytes())
    assert sha("screen.py")==parent["driver"]
    records = []
    stored = []
    for ix,(r,y) in enumerate(zip(rows(),parent["rows"],strict=True)):
        assert r["base"]==y["base"] and r["f"]==y["function"]
        e = ((int(r["base"],16)>>23)&255)-127
        per = []
        for s,(old,parts) in enumerate(y["prices"]):
            cap = 0
            for j,(p,src) in enumerate(zip(parts,r["parts"],strict=True)):
                keep=[]
                avail = layered(p,src,s,r["f"],e,keep)
                cap+=avail
                if avail<p[0]:
                    stored.append([ix,s,j,avail,keep])
            per.append(min(old,cap))
        records.append({"f":r["f"],"base":r["base"],"by_shift":per,"cap":max(per)})
    raw = "".join(json.dumps(t,separators=(",",":"))+"\n" for t in stored).encode()
    (HERE/"proofs.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    groups = {f:sum(N-v["cap"] for v in records if v["f"]==f) for f in ("exp","sigmoid","tanh")}
    return {"driver":sha("layers.py"),"parent":sha("screen.json"),"prior_audit":sha("audit.json"),
            "levels":LEVELS,"raw_sha256":sha256(raw).hexdigest(),"compressed":sha("proofs.jsonl.gz"),
            "improved_parts":len(stored),"cuts":sum(len(t[4]) for t in stored),
            "loss":groups,"total":sum(groups.values()),"seconds":round(monotonic()-start,3),"rows":records}


if __name__=="__main__":
    v=run()
    save("layers.json",v)
    print(v["loss"],v["total"],v["improved_parts"],v["cuts"],v["seconds"])
