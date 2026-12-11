"""Engineering comparison: only paired public exp history and group means."""
from collections import Counter
import gzip
import json
import math

from check import ARCH, history
from synth import HERE, M, MODES, SIGN, digest, sha, save

OLD = dict(zip(ARCH,(18960,20500)))


def weights(w):
    e = w >> 23 & 255
    n = 64 if 96 <= e <= 134 else 4
    j = (w % M)*n//M
    def mass(i):
        return math.erfc(math.ldexp(1+i/n,e-127)/(3*math.sqrt(2)))
    typ = (0.9 if w >= SIGN else 0.1)*(mass(j)-mass(j+1)) if 0 < e < 255 else 0.
    return typ, (1/(78*n) if n==64 else 0.), 1/(512*n)


def compute(root,d,meta):
    target = json.loads((root/"target.json").read_bytes())
    assert sha(root/"machine.py")==target["driver"] and sha(root/"host.json")==target["host"]
    assert all(sha(root/n)==h for obj in target["objects"].values() for n,h in obj["files"].items())
    assert sha(root/"trace.jsonl.gz")==target["trace"]
    raw = gzip.decompress((root/"trace.jsonl.gz").read_bytes())
    assert digest(raw)==target["plain"]
    data = {v[0]:v for v in map(json.loads,raw.splitlines()) if v[1]}
    assert data.keys()==d[ARCH[0]].keys()
    W = {w:weights(w) for w in data}
    assert all(abs(math.fsum(v[i] for v in W.values())-1)<2e-12 for i in range(3))
    result = {}
    for dual,mode in enumerate(MODES):
        ratio = 1.
        gifted = 1.
        fees = {}
        for arch in ARCH:
            label = mode+"-"+arch
            obj = target["objects"][label]
            col = target["columns"].split().index(label)
            added = sum(obj["all_alloc"].values())
            buckets = {k:Counter() for k in ("positive","negative","outside")}
            prices = {}
            for w,r in data.items():
                ref,old = d[arch][w]
                assert ref==r[2]
                y,fee = r[3+dual],r[col]
                active = (w>>23&255)==127 and (dual or w<SIGN)
                b = buckets[("negative" if w>=SIGN else "positive") if active else "outside"]
                new = fee + (0 if y else old)
                b.update(n=1, hits=int(bool(y)), base=old, probe=fee, overlay=new,
                         hit_old=old if y else 0, hit_probe=fee if y else 0,
                         reject_probe=0 if y else fee, fallback=0 if y else old)
                prices[w] = old,new,min(old,new)
            for v in buckets.values():
                if v:
                    v["mean_old"] = v["base"]/v["n"]
                    v["mean_overlay"] = v["overlay"]/v["n"]
            means = [[math.fsum(W[w][i]*v[k] for w,v in prices.items()) for i in range(3)] for k in range(3)]
            baseline = meta["targets"][arch]["lanes"]["exp"]["per_source"]["50"]
            assert all(abs(means[0][i]-baseline[i])<4e-11 for i in range(3))
            def delta(k):
                return math.prod((means[k][i]/means[0][i])**(weight/6)
                                 for i,weight in enumerate((.55,.30,.05)))
            size = (1+added/(65536+OLD[arch]))**.25
            ratio *= delta(1)*size
            gifted *= delta(2)
            fees[arch] = {"by_domain":buckets,"added_bytes_all_alloc":added,
                          "package_bytes":OLD[arch]+added,"exp_means_base_overlay_pick":means,
                          "instruction_factor":delta(1),"size_factor":size}
        result[mode] = {"targets":fees,"overall_proxy":ratio,"free_pick_no_bytes":gifted}
    return {"target":sha(root/"target.json"),"modes":result}


if __name__=="__main__":
    d,meta = history()
    out = {"driver":sha("price.py"),"grid":meta["raw_sha256"],"old_package_bytes":OLD,
           "scope":"Paired dev exp only. Other lanes and tail factors unchanged. Probe+full #50 on each decline including outside, no extra glue. All ELF allocated sections counted. Pick takes better same-word cost, free dispatch/bytes.",
           "initial":compute(HERE/"first",d,meta),"shared_product":compute(HERE,d,meta)}
    save("price.json",out)
    for phase in ("initial","shared_product"):
        for k,r in out[phase]["modes"].items():
            print(phase,k,r["overall_proxy"],r["free_pick_no_bytes"])
            for a,v in r["targets"].items():
                print(a,v["added_bytes_all_alloc"],[(s,b["hits"],b["n"],b["mean_old"],b["mean_overlay"])
                    for s,b in v["by_domain"].items() if b])
