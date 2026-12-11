"""Price the actual region and public #50 same-word fallback, including misses."""
from collections import defaultdict
import gzip
import json
import math
from test import HERE, FN, ISA, dev, util, sha, dig, save


def widths():
    path = HERE.parent/"central-budget/screen.py"
    assert sha(path) == "aa275c653fbbf93dbae82e57238cb63612eecc4dd77358756fb59b6e1543260a"
    s = util.spec_from_file_location("widths",path)
    m = util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def compute():
    m = widths()
    t = json.loads((HERE/"target.json").read_bytes())
    assert t["driver"]==sha("target.py") and t["host"]==sha("host.json")
    assert all(sha(k)==v for b in t["steps"].values() for k,v in b["files"].items())
    raw = gzip.decompress((HERE/"probe.jsonl.gz").read_bytes())
    assert dig(raw) == t["plain"] and sha("probe.jsonl.gz")==t["trace"]
    rows = {(f,w):v for f,w,*v in map(json.loads,raw.splitlines())}
    assert len(rows) == t["rows"]
    oldsize = (18960,20500)
    sizes = {k:[8192]*2 for k in ("paid","gift_projection","gift_after_coordinate",
                                 "free_outside","gift_after_coordinate_free_outside")}
    sizes["keep_old"] = [s+sum(t["steps"][a+"-3"]["sections"].values()) for a,s in zip(ISA,oldsize)]
    hist,meta = dev()
    base = {}
    for i,arch in enumerate(ISA):
        for f,name in enumerate(FN):
            d = hist[arch,f]
            v = [(w,n) for w,(y,n) in d.items()]
            weights = m.measure(m.strata(v),name,lambda f,s:None)
            def means(vals):
                return [math.fsum(weights[:,k]*vals) for k in range(3)]
            old = means([n for _,n in v])
            b = meta["targets"][arch]["lanes"][name]["per_source"]["50"]
            assert max(abs(x-y) for x,y in zip(old,b[:3])) < 3e-11
            entries = []
            wins = 0
            for w,(y,n) in d.items():
                r = rows[f,w]
                assert r[0] and r[2] == y
                stage = r[1]
                x,j,k = r[7+3*i:10+3*i]
                entries.append((n,stage,x,j,k))
                wins += int(stage=="hit" and k<n)
            data = {"base":old,"paired_faster":wins,
                    "sample_hits":sum(s=="hit" for _,s,*_ in entries),
                    "hit_mass":means([int(s=="hit") for _,s,*_ in entries]),
                    "attempt_mass":means([int(s!="outside") for _,s,*_ in entries])}
            data["paid"] = data["keep_old"] = means([k+(0 if s=="hit" else n) for n,s,x,j,k in entries])
            data["free_outside"] = means([n if s=="outside" else k+(0 if s=="hit" else n)
                                           for n,s,x,j,k in entries])
            data["gift_projection"] = means([j+(n if s in ("outside","seam") else 0)
                                              for n,s,x,j,k in entries])
            data["gift_after_coordinate"] = means([x+(n if s=="outside" else 0) for n,s,x,j,k in entries])
            data["gift_after_coordinate_free_outside"] = means([x if s!="outside" else n
                                                               for n,s,x,j,k in entries])
            data["central_mass"] = means([int(s!="outside") for n,s,x,j,k in entries])
            base[arch+"/"+name] = data
    reports = {}
    for key,sz in sizes.items():
        factor = math.prod((65536+a)/(65536+b) for a,b in zip(sz,oldsize))**.25
        def proxy(added):
            return factor*math.prod(((r[key][i]+added*r["central_mass"][i])/r["base"][i])**(power/6)
                  for r in base.values() for i,power in enumerate((.55,.30,.05)))
        ceiling = None
        if key.startswith("gift_after") and proxy(0)<.9:
            l,h = 0.,200.
            for _ in range(50):
                mid = (l+h)/2
                if proxy(mid)<.9:
                    l = mid
                else:
                    h = mid
            ceiling = h
        reports[key] = {"size":sz,"size_factor":factor,"proxy":proxy(0),"uniform_follow_on_ceiling":ceiling}
    return {"driver":sha("cost.py"),"target":sha("target.json"),"trace":t["trace"],
            "history":meta["raw_sha256"],"weights":sha(m.HERE/"screen.py"),
            "order":"typical wide uniform, unchanged Hard and tail; declines add full same-word historical cost, no extra transfer",
            "lanes":base,"reports":reports}


if __name__=="__main__":
    c = compute()
    save("cost.json",c)
    print({k:(v["proxy"],v["uniform_follow_on_ceiling"]) for k,v in c["reports"].items()})
    print({k:[v["paired_faster"],v["sample_hits"]] for k,v in c["lanes"].items()})
