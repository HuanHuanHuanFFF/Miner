"""Verify improved density cuts, reconstruct all layer counts and pair costs."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
import gzip
import json
from math import lcm,gcd,prod
from pathlib import Path
import sys

from audit import cap
from screen import HERE,ROOT,N,U,Q,DX,DY,rows,sha,save


def check(h,u,v,count,n,s,k,K):
    L,W = (1<<s),(Q>>s)
    D = 127//(h-1)
    assert (D+1)*(h-1)>127
    R = lcm(*range(1,D+1))
    assert D*(2+127*(2+127*K)) < W
    delta = F(2,h-1)+127*K
    spread = max(0,65-h)*delta
    radius = 1+max(127**2*K/8,spread)
    x,y = u*DX,v*DY
    assert k > 4*radius/(x*y)+L*(K+2*delta/x)*(K+2*delta/y)
    x,y = (n-1)*DX,255*DY
    room = F(W*gcd(Q,R),R**2)
    assert K*x*y+L*(K*x+2*delta)*(K*y+2*delta)+4*radius < room
    a = Counter(len(range(i,n,u)) for i in range(u))
    b = Counter(len(range(j,256,v)) for j in range(v))
    assert count == sum(m*r*(i*j-cap(i,j)) for i,m in a.items() for j,r in b.items())


def replay():
    d = json.loads((HERE/"layers.json").read_bytes())
    old = json.loads((HERE/"screen.json").read_bytes())
    data = gzip.decompress((HERE/"proofs.jsonl.gz").read_bytes())
    assert sha("layers.py")==d["driver"] and sha("proofs.jsonl.gz")==d["compressed"]
    assert sha("screen.json")==d["parent"] and sha("audit.json")==d["prior_audit"]
    assert sha256(data).hexdigest()==d["raw_sha256"]
    updates = {tuple(t[:3]):t[3:] for t in map(json.loads,data.splitlines())}
    assert len(updates) == d["improved_parts"]
    checked = 0
    for i,(r,src,prev) in enumerate(zip(d["rows"],rows(),old["rows"],strict=True)):
        assert r["f"]==src["f"] and r["base"]==src["base"]
        e = ((int(r["base"],16)>>23)&255)-127
        factor = 2 if r["f"]=="tanh" else 1
        for s,(total,parts) in enumerate(prev["prices"]):
            sum_cap=0
            for j,((m,lo,n,_),p) in enumerate(zip(parts,src["parts"],strict=True)):
                if (i,s,j) in updates:
                    val,cert = updates.pop((i,s,j))
                    k = F(p["k_floor_q128"],U)
                    max_v = F(1+p["rate_floor_q128"]+p["spread_upper_q128"],U)
                    K = min(F(2)**(2*e-22),max_v*F(2)**(e-23))*factor
                    assert 0 < k <= K
                    # Sum deficits implied by each successive enlargement of
                    # the sparse set. This is the transpose of the layer sum.
                    lost = last = 0
                    assert [q[0] for q in cert]==sorted(set(q[0] for q in cert))
                    for h,pop,u,v in cert:
                        assert h in d["levels"] and pop>last
                        check(h,u,v,pop,n,s,k,K)
                        lost += (pop-last)*(129-h)
                        last = pop
                        checked += 1
                    assert val == p["n"]-lost and val<m
                    m = val
                sum_cap += m
            assert min(total,sum_cap)==r["by_shift"][s]
        assert r["cap"]==max(r["by_shift"])
    assert not updates and checked == d["cuts"]
    assert sum(N-v["cap"] for v in d["rows"])==d["total"]
    return d


def run():
    d = replay()
    # The older price module imports its own screen helper by local name.
    old = sys.modules.pop("screen")
    sys.path.insert(0,str(ROOT))
    try:
        import price as p
        assert Path(p.__file__).resolve()==ROOT/"price.py"
        lanes,pins = p.history()
    finally:
        sys.modules["screen"]=old
        sys.path.pop(0)
    rates = {}
    for fee,miss in ((0,"tag"),(8,"free"),(8,"tag"),(8,"post"),(14,"post")):
        groups = {}
        for (t,f),v in lanes.items():
            cap_by_row = {int(r["base"],16):r["cap"] for r in d["rows"] if r["f"]==f}
            groups[t+"/"+f] = [p.tally(v,f,z,cap_by_row,fee,miss) for z in range(3)]
        inst = prod((b/a)**w for h in groups.values() for w,(a,b,_) in zip(p.POWERS,h))**(1/6)
        ratio = [inst*prod((65536+4096+m+v*n)/(65536+n)
                           for m,n in zip(p.FRONT,p.OLD))**.25 for v in (0,1)]
        rates[f"{fee}/{miss}"] = {"groups":groups,"bank_then_plus_old":ratio}
    return {"driver":sha("replay_layers.py"),"helper":sha("audit.py"),
            "parent":sha("layers.json"),"verified_cuts":d["cuts"],"loss":d["total"],
            "pins":pins,"tables":4096,"rates":rates}


if __name__=="__main__":
    doc=run()
    save("verified.json",doc)
    print(doc["loss"],doc["verified_cuts"])
    print({k:v["bank_then_plus_old"] for k,v in doc["rates"].items()})
