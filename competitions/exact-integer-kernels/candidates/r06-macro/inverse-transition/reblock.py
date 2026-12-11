"""Allow two proofs to share an endpoint (but never the same split gap)."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
import gzip
import json
from math import prod
from pathlib import Path

HERE=Path(__file__).resolve().parent


def sha(b):
    return sha256(b).hexdigest()


def gap(rr, ts):
    t=[prod(F(rr[3]-rr[j],rr[i]-rr[j]) for j in range(3) if i!=j) for i in range(3)]
    s=[sorted((v*(q-1),v*q)) for v,q in zip(t,ts[:3],strict=True)]
    return max(sum(x for x,y in s)-ts[3],ts[3]-1-sum(y for x,y in s))


def repack(data,unit):
    out={}
    for f,old in data.items():
        pool={}
        cand={}
        for r,t,u in old:
            for k,v,s in zip(r,t,u,strict=True):
                assert pool.setdefault(k,(v,s))==(v,s)
            if not unit or all(u):
                g=gap(r,t)
                assert g>0
                cand[r[0],r[-1]]=(r,t,g)
        k=sorted(r for r,(_,status) in pool.items() if not unit or status)
        for i in range(len(k)-3):
            r=k[i:i+4]
            t=[pool[i][0] for i in r]
            g=gap(r,t)
            if g>0:
                cand[r[0],r[-1]]=(r,t,g)
        last=-1
        packed=[]
        touch_examples=[]
        for (l,h),(r,t,g) in sorted(cand.items(),key=lambda p:(p[0][1],p[0][0])):
            # A split *after* word j affects the certificate iff l<=j<h.
            # Equality here permits a common endpoint, not a common split.
            if l>=last:
                if l==last and not touch_examples:
                    touch_examples=[packed[-1],[r,t,str(g)]]
                last=h
                packed.append([r,t,str(g)])
        assert all(a[0][-1]<=b[0][0] for a,b in zip(packed,packed[1:]))
        out[f]={"pool":len(k),"proven_split_ranges":len(cand),
                "disjoint_split_ranges":len(packed),"packing_sha256":sha(json.dumps(packed,separators=(",",":")).encode()),
                "first_shared_endpoint_example":touch_examples}
    return out


def run():
    q=(HERE/"screen.json").read_bytes()
    a=(HERE/"audit.json").read_bytes()
    s,u=map(json.loads,(q,a))
    assert u["screen_sha256"]==sha(q)
    z=(HERE/"witnesses.jsonl.gz").read_bytes()
    assert sha(z)==s["gzip_sha256"]==u["witness_gzip_sha256"]
    d=defaultdict(list)
    for l in gzip.decompress(z).splitlines():
        f,r,t,_,_,_,pair=json.loads(l)
        r,t=([int(x,16) for x in v] for v in (r,t))
        unit=[abs(int(x,16)-int(y,16))==1 for x,y in pair]
        d[f].append((r,t,unit))
    base=sum(map(len,d.values()))
    full,unit=repack(d,False),repack(d,True)
    nf,nu=(sum(v["disjoint_split_ranges"] for v in j.values()) for j in (full,unit))
    assert base==4786 and nf>base and nu>=852
    return {"driver_sha256":sha(Path(__file__).read_bytes()),
            "screen_sha256":sha(q),"audit_sha256":sha(a),"trace_sha256":sha(z),
            "original_lower_bound":base+len(d),"full_packing":full,"unit_jump_only_packing":unit,
            "piece_count_lower_bound":nf+len(d),"unit_jump_piece_count_lower_bound":nu+len(d),
            "scope":"Reuse only frozen certified thresholds. Same projection only. Greedy packing of original and sliding consecutive-four certificates; not a claim of maximal inverse cover complexity."}


if __name__=="__main__":
    r=run()
    (HERE/"reblock.json").write_bytes((json.dumps(r,indent=2)+"\n").encode("ascii"))
    print("PASS stronger piece lower bounds on the same frozen evidence:",r["piece_count_lower_bound"],r["unit_jump_piece_count_lower_bound"])
