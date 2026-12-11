"""Best historical allocations under necessary word capacities. No score samples."""
from collections import defaultdict
import gzip
import json
import math
from zipfile import ZipFile

from screen import HERE, FN, N, METHODS, stamp, digest, save

DEV = HERE.parents[1]/"r05-resume/measurement/artifact-48755072668.zip"
TRACE = HERE.parent/"dispatch-code"
TGT = ("rv32im","thumbv6m")
POWERS = (.55,.30,.05)
OLD = (18960,20500)
FRONT = (12688,12568)
BASE = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
GRANULE = N//64


def weight(w, f):
    sign = w >> 31
    e = w >> 23 & 255
    n = 64 if 96 <= e <= 134 else 4
    j = (w%N)//(N//n)
    def density(sd):
        q = math.sqrt(2)*sd
        a = math.ldexp(1+j/n, e-127)
        b = math.ldexp(1+(j+1)/n, e-127)
        return math.erfc(a/q)-math.erfc(b/q)
    if e in (0,255):
        t = 0.
    elif f == "exp":
        t = (.9 if sign else .1)*density(3)
    else:
        t = .5*(.8*density(3)+.2*density(1))
    return t, 1/(78*n) if 96 <= e <= 134 else 0., 1/(512*n)


def history():
    flat = (TRACE/"flat-trace.jsonl.gz").read_bytes()
    trace = json.loads((TRACE/"flat-result.json").read_bytes())
    assert digest(flat) == trace["trace_sha256"] == "c29b4145560e50082ea434056847eb36c3506e03e29adf7802d895548fd9af3f"
    assert tuple(trace["targets"][t]["sum"] for t in TGT) == FRONT
    paths = {}
    for row in gzip.decompress(flat).splitlines():
        f,w,i,r,kind,y,z,*ns = json.loads(row)
        paths[f,w] = kind, y, ns
    with ZipFile(DEV) as a:
        m = json.loads(a.read("r05-public-portfolio.json"))
        raw = a.read("r05-public-portfolio.jsonl.gz")
    assert digest(raw) == m["raw_sha256"] == "fb1f8c067fe333b8491d405648b77730a0cd67fd5aaa52cfb9fd280520654b3d"
    assert m["source_sha256"]["50"] == BASE
    lanes = {(t,f): [] for t in TGT for f in FN}
    for record in gzip.decompress(raw).splitlines():
        t,f,word,expected,counts = json.loads(record)
        w = int(word,16)
        tag,y,ns = paths[f,w]
        assert int(expected,16) == y
        lanes[t,f].append((w, weight(w,f), counts["50"], ns[TGT.index(t)], tag == "varying"))
    for (t,f),rows in lanes.items():
        assert len(rows) == len({r[0] for r in rows}) == 6728
        for g,prior in enumerate(m["targets"][t]["lanes"][f]["per_source"]["50"]):
            assert abs(math.fsum(r[1][g] for r in rows)-1) < 1e-12
            assert abs(math.fsum(r[1][g]*r[2] for r in rows)-prior) < 1e-10
    return lanes, {"flat": digest(flat), "raw": digest(raw), "public": BASE}


def tally(rows, f, g, caps, fee, miss):
    # Each stratum uses the historical representative's cost and uniform density.
    prior = total = 0.
    choices = defaultdict(list)
    for w,probs,old,probe,varies in rows:
        wt = probs[g]
        prior += old*wt
        base = w&-N
        hit = probe+fee*varies
        if base not in caps:
            total += hit*wt
            continue
        assert varies
        charge = {"free": 0, "tag": (7 if f == "tanh" else 8)+1, "post": hit+1}[miss]
        total += wt*(old+charge)
        choices[base].append((wt*(old+charge-hit), wt, w//GRANULE))
    assert caps.keys() == choices.keys()
    deferred = 0.
    for k, cells in choices.items():
        assert len({c[2] for c in cells}) == len(cells) == 64
        for i in (0,1):
            left = caps[k]
            for c in sorted(cells, key=lambda c:-c[i]):
                take = min(left,GRANULE)
                if not i:
                    total -= max(c[0],0)*take/GRANULE
                else:
                    deferred += c[1]*(1-take/GRANULE)
                left -= take
            assert left == 0
    return [prior, total, deferred]


def main():
    start = stamp()
    lanes, hashes = history()
    source = (HERE/"caps.json").read_bytes()
    rr = json.loads(source)["rows"]
    sizes = {k:tuple(a+4096+(b if k == "with_old" else 0) for a,b in zip(FRONT,OLD))
             for k in ("free_closure", "with_old")}
    cases = {
        "oracle": ((0,0),"free"),
        "oracle_tag": ((0,0),"tag"),
        "eight_free": ((8,8),"free"),
        "eight_tag": ((8,8),"tag"),
        "eight_post": ((8,8),"post"),
        "ledger": ((10,9),"post")}
    detail = {}; summary = {}
    for key in ("ignore_caps", *METHODS):
        caps = {f: {int(r["base"],16): N if key=="ignore_caps" else r["caps"][key]
                   for r in rr if r["f"] == f} for f in FN}
        for name, (fees, miss) in cases.items():
            label = key+"/"+name
            d = detail[label] = {t+"/"+f: [tally(rows,f,g,caps[f],fees[TGT.index(t)],miss)
                                            for g in range(3)] for (t,f),rows in lanes.items()}
            ratio = math.exp(math.fsum(power*math.log(total/prior)/6 for arr in d.values()
                for power,(prior,total,_) in zip(POWERS,arr,strict=True)))
            summary[label] = {k: ratio*math.prod((65536+s)/(65536+b) for s,b in zip(size,OLD))**.25
                              for k,size in sizes.items()}
            if name == "oracle":
                print(key, "Typical defer", [round(d[TGT[0]+"/"+f][0][2],6) for f in FN])
            print(label, [round(v,6) for v in summary[label].values()])
    save("budget.json", {"start": start, "finish": stamp(), "hashes": hashes,
             "caps_sha256": digest(source), "script_sha256": digest((HERE/"price.py").read_bytes()),
             "targets": TGT, "old_bytes": OLD, "total_bytes": sizes, "grid": sum(map(len,lanes.values())),
             "cases": cases, "powers": POWERS, "groups": ["Typical","Wide","Uniform"],
             "scope": "Development only. Historical #50 body on each miss. Hard and tail cancel. "
                      "Allow different hit allocations by target, stratum, group. No validation.",
             "summary": summary, "details_order": ["prior", "minimum_model", "defer_mass_lower"],
             "details": detail})


if __name__ == "__main__":
    main()
