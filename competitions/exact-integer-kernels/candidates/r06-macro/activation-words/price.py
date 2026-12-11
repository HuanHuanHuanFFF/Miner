"""Paired seedless engineering costs. Only the two activation functions change."""
from collections import Counter
import gzip
import json
import math

from check import ARCH,history
from synth import HERE,FN,M,S,digest,sha,save

OLD = (18960,20500)


def mass(w):
    e = w>>23&255
    n = 64 if 96<=e<=134 else 4
    j = w%M*n//M
    def tail(i,s):
        return math.erfc(math.ldexp(1+i/n,e-127)/(s*math.sqrt(2)))
    typ = sum(v*(tail(j,s)-tail(j+1,s)) for s,v in ((3,.4),(1,.1))) if 0<e<255 else 0.
    return typ,1/(78*n) if n==64 else 0.,1/(512*n)


def run():
    d,meta = history()
    t = json.loads((HERE/"target.json").read_bytes())
    assert sha("machine.py")==t["driver"] and sha("host.json")==t["host"]
    assert all(sha(n)==v for x in t["objects"].values() for n,v in x["files"].items())
    assert sha("trace.jsonl.gz")==t["trace"]
    raw = gzip.decompress((HERE/"trace.jsonl.gz").read_bytes())
    assert digest(raw)==t["plain"]
    grid = {(v[0],v[1]):v for v in map(json.loads,raw.splitlines()) if v[2]}
    assert len(grid)==2*6728
    lanes = {}
    added = []
    for i,arch in enumerate(ARCH):
        obj = t["objects"][arch]
        added.append(sum(obj["all_alloc"].values()))
        for f,name in enumerate(FN):
            lane = d[arch,f]
            W = {w:mass(w) for w in lane}
            by = {k:Counter() for k in ("positive","negative","outer")}
            costs = {}
            for w,(y,n) in lane.items():
                r = grid[f,w]
                assert r[3]==y and r[4] in (0,y)
                active = (w>>23&255)==127
                hit = bool(r[4])
                assert active or not hit
                fee = r[5+i]
                new = fee+(0 if hit else n)
                b = by[("negative" if w>=S else "positive") if active else "outer"]
                b.update(n=1,hits=int(hit),old=n,overlay=new,hit_probe=fee if hit else 0,
                         faster=int(hit and fee<n),old_hits=n if hit else 0,
                         decline_probe=0 if hit else fee,fallback=n if not hit else 0)
                costs[w] = n,new,new if active else n,min(n,new)
            assert by["positive"]["n"]==by["negative"]["n"]==64
            means = [[math.fsum(W[w][j]*c[k] for w,c in costs.items()) for j in range(3)] for k in range(4)]
            baseline = meta["targets"][arch]["lanes"][name]["per_source"]["50"]
            assert max(abs(a-b) for a,b in zip(means[0],baseline))<4e-11
            domain = [by[k] for k in ("positive","negative")]
            summary = {k:sum(b[k] for b in domain) for k in ("hits","faster","old","overlay")}
            lanes[arch+"/"+name] = {"by":by,"in_domain":summary,"means":means}
            print(arch,name,summary,summary["old"]/128,summary["overlay"]/128)
    results = {}
    for k,label in enumerate(("overlay","free_outer","free_pick"),1):
        inst = math.prod((v["means"][k][j]/v["means"][0][j])**(a/6)
                         for v in lanes.values() for j,a in enumerate((.55,.30,.05)))
        size = math.prod(1+delta/(65536+orig) for delta,orig in zip(added,OLD))**.25 if k==1 else 1.
        results[label] = {"instruction":inst,"size":size,"overall_proxy":inst*size}
    print(results)
    return {"code":sha("price.py"),"target":sha("target.json"),"paired":meta["raw_sha256"],
            "model":"Public grid #50 exp and unmeasured factors fixed. Probe + old on decline; no extra call glue. Overlay charges all allocated ELF sections. Free scenarios waive added bytes and outer probes, free_pick also chooses old on any word.",
            "old":OLD,"added":added,"order":"base overlay free_outer free_pick",
            "lanes":lanes,"results":results}


if __name__=="__main__":
    save("price.json",run())
