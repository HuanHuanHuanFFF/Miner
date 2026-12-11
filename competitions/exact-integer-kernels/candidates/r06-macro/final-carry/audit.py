"""Check individual cuts via rationals, then relax the depth limit independently."""
from collections import Counter
from fractions import Fraction as F
import gzip
import json
from math import prod
from pathlib import Path

from screen import HERE, Q, ROOT, STRIDE, LANES, digest, parse


def audit():
    doc = json.loads((HERE/"screen.json").read_bytes())
    assert doc["driver_sha256"] == digest((HERE/"screen.py").read_bytes())
    assert doc["freeze_sha256"] == digest((HERE/"FREEZE.md").read_bytes())
    z = (HERE/"ranks.u32le.gz").read_bytes()
    c = (HERE/"cuts.jsonl.gz").read_bytes()
    assert digest(z) == doc["gzip_sha256"] and digest(c) == doc["cuts_gzip_sha256"]
    raw = gzip.decompress(z)
    cert = gzip.decompress(c)
    assert digest(raw) == doc["ranks_sha256"] and digest(cert) == doc["cuts_raw_sha256"]
    data = parse(raw,True)
    cuts = {}
    examples = {}
    for line in cert.splitlines():
        g,e,start,n,depth,kind,*ts = json.loads(line)
        assert n >= STRIDE*2 and n&(n-1) == 0 and start%n == 0 and 0 <= start <= ROOT-n
        key = (g,e,start,n)
        assert key not in cuts and all(-n//2 <= t < n//2 for t in ts)
        center = start+n//2
        y = data[g,e]
        a = [y[center+t] for t in ts]
        if kind == "poly":
            assert len(set(ts)) == len(ts) == depth+2 and 1 <= depth <= 8
            w = [F(1,prod(x-u for u in ts if x != u)) for x in ts]
            assert all(sum(ww*x**k for ww,x in zip(w,ts)) == 0 for k in range(depth+1))
            need = abs(sum(ww*yy for ww,yy in zip(w,a)))
            cap = sum(abs(ww)*(F(1,2)+F(2*abs(x),Q)) for ww,x in zip(w,ts))
            assert need > cap
            evidence = [str(need),str(cap)]
        else:
            assert depth == 9 and len(ts) == 2
            slope = [F(v-y[center],t) for v,t in zip(a,ts)]
            r = [F(1,abs(t)) for t in ts]
            if kind == "integer":
                left = max(x-e-F(1,2) for x,e in zip(slope,r))
                right = min(x+e+F(1,2) for x,e in zip(slope,r))
                assert -((-left)//1) > right//1
                evidence = [str(left),str(right)]
            else:
                assert kind == "chain"
                scale = min(abs(F(t,n)) for t in ts)
                inner = F(abs(ts[0]-ts[1]),2*n)+F(1,Q)
                hi = inner/(1-scale)
                assert inner+scale*hi == hi
                need = abs(slope[1]-slope[0])-sum(r)
                assert need > hi
                evidence = [str(need),str(hi)]
        examples.setdefault(kind,{"node":key,"center_rank":y[center],"offsets":ts,
                                  "ranks":a,"test":evidence})
        cuts[key] = depth
    assert len(cuts) == doc["certificates"]
    def budget(max_order,only_jumps=False):
        # If no witness stored, optimistically allow one affine leaf and ignore
        # any descendants. Otherwise charge the cheaper of leaf and two children.
        def rec(g,e,start,n):
            veto = cuts.get((g,e,start,n),0)
            if not veto or (only_jumps and veto < 9):
                return 12
            one = 12+4*veto if veto < max_order else 10**9
            return min(one,rec(g,e,start,n//2)+rec(g,e,start+n//2,n//2))
        return {str(e):sum(rec(g,e,0,ROOT) for g in range(5)) for e in range(-5,4)}
    bins = {k:budget(*v) for k,v in {"depth8":(8,), "any_finite":(9,),
                                      "only_unconditional_vetoes":(9,True)}.items()}
    total = {k:sum(t.values()) for k,t in bins.items()}
    assert total["depth8"] == doc["byte_lb"]
    return {"driver_sha256":digest(Path(__file__).read_bytes()),
            "screen_sha256":digest((HERE/"screen.json").read_bytes()),
            "verified_natural_ranks":len(raw)//4, "cuts":len(cuts),
            "blocked_through_depth_9_means_all":dict(sorted(Counter(cuts.values()).items())),
            "examples":examples,"lower_bytes_by_input_exponent":bins,"lower_bytes":total}


if __name__ == "__main__":
    r = audit()
    (HERE/"audit.json").write_bytes((json.dumps(r,indent=2)+"\n").encode())
    print(r["verified_natural_ranks"],r["cuts"],r["lower_bytes"])
