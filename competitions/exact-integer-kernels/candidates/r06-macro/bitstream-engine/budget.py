"""Restricted #50 historical development diagnostics and full front/closure scenarios."""
from collections import defaultdict
import gzip
import json
import math
from pathlib import Path
from zipfile import ZipFile

from screen import HERE, FN, N, R, S, FIX, LO, HI, stamp, digest, dump

DEV = HERE.parents[1]/"r05-resume/measurement/artifact-48755072668.zip"
ZIP_SHA = "23fca8599904704734047723a341e658d65b3854d9b1a923ad7e14457e43c1df"
REF = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
TGT = ("rv32im", "thumbv6m")
W = (.55,.30,.05)
OLD = dict(zip(TGT,(18960,20500)))
TEXT = dict(zip(TGT,(672,408)))
DATA = 432*8+N*2
SCHED = dict(zip(TGT,((28,26,6),(30,29,8))))
GS = R//8


def weight(w, f):
    sign = w>>31
    e = (w>>23)&255
    n = 64 if 96<=e<=134 else 4
    i = (w&0x7fffff)//((1<<23)//n)
    if e not in (0,255):
        a, b = math.ldexp(1+i/n,e-127),math.ldexp(1+(i+1)/n,e-127)
        def gauss(sd):
            q = sd*math.sqrt(2)
            return math.erfc(a/q)-math.erfc(b/q)
        t = (.9 if sign else .1)*gauss(3) if f=="exp" else .5*(.8*gauss(3)+.2*gauss(1))
    else:
        t = 0.
    return (t, 1/(78*n) if 96<=e<=134 else 0., 1/(512*n))


def history():
    assert digest(DEV.read_bytes()) == ZIP_SHA
    with ZipFile(DEV) as archive:
        note = json.loads(archive.read("r05-public-portfolio.json"))
        b = archive.read("r05-public-portfolio.jsonl.gz")
    assert digest(b) == note["raw_sha256"] and note["source_sha256"]["50"] == REF
    assert note["scope"] == ("custom diagnostic only; no score corpus, hard or seed; "
                             "optimistic score proxy hard 1, size 0")
    old = {(t,f):{} for t in TGT for f in FN}
    for ln in gzip.decompress(b).splitlines():
        t,f,raw,_,steps = json.loads(ln)
        w = int(raw,16)
        assert w not in old[t,f]
        old[t,f][w] = (steps["50"],weight(w,f))
    for (t,f),ws in old.items():
        assert len(ws)==6728
        for g in range(3):
            assert abs(math.fsum(p[g] for _,p in ws.values())-1.) < 1e-12
            glob = math.fsum(p[g]*c for c,p in ws.values())
            assert abs(glob-note["targets"][t]["lanes"][f]["per_source"]["50"][g]) < 1e-10
    return old,digest(b)


def price(words, g, fee, caps):
    # Developer strata treated as constant mass density and measured cost per word.
    hit, miss, out = fee
    old = changed = 0.
    slots = defaultdict(list)
    for w,(c,p) in words.items():
        wgt = p[g]
        old += c*wgt
        if not LO <= (w & (S-1)) < HI:
            changed += (c+out)*wgt
        else:
            changed += (c+miss)*wgt
            slots[w&-R].append(((c+miss-hit)*wgt,wgt,w//GS))
    saved = capacity_mass = used = 0.
    assert slots.keys()==caps.keys()
    for base,items in slots.items():
        assert {x[2] for x in items} == set(range(base//GS,base//GS+8))
        for order in (0,1):
            left = caps[base]
            for benefit, prob, _ in sorted(items, key=lambda item:-item[order]):
                taken = min(left,GS)
                if order:
                    capacity_mass += prob*taken/GS
                elif benefit>0:
                    saved += benefit*taken/GS
                    used += prob*taken/GS
                left -= taken
            assert left == 0
    return {"old":old,"model":changed-saved,"hit_mass_optimum":used,
            "hit_mass_capacity":capacity_mass}


def main():
    start = stamp()
    old, trace = history()
    raws = {n:(HERE/n).read_bytes() for n in ("screen.json","lock.json","LEDGER.md")}
    screen,lock = map(json.loads,(raws["screen.json"],raws["lock.json"]))
    assert lock["freeze_sha256"]==screen["freeze_sha256"]==FIX
    caps = {mode:{f:{} for f in FN} for mode in ("all","any","fixed","locked")}
    for r, v in zip(screen["rows"],lock["rows"],strict=True):
        f,w = r["function"], int(r["base"],16)
        assert (f,w) == (v["function"],int(v["base"],16))
        caps["all"][f][w] = R
        caps["any"][f][w] = r["hits_any"]
        caps["fixed"][f][w] = r["hits_fixed"]
        caps["locked"][f][w] = 0 if v["must_reject_all_words"] else R
    sizes = {"front_only":{t:TEXT[t]+DATA for t in TGT},
             "hypothetical_all_8KiB":{t:8192 for t in TGT},
             "old_plus_front":{t:TEXT[t]+DATA+OLD[t] for t in TGT}}
    costs = {name:{t:fee for t in TGT} for name,fee in
             (("gift_front",(0,0,0)),("both_at_25_no_miss_fee",(25,0,0)))}
    costs["pay_hits_only"] = {t:(SCHED[t][0],0,0) for t in TGT}
    costs["scheduled"] = SCHED
    groups,summary = {},{}
    for mode, by_f in caps.items():
        for style,sched in costs.items():
            key = mode+"/"+style
            groups[key] = d = {t+"/"+f:[price(ws,g,sched[t],by_f[f]) for g in range(3)]
                               for (t,f),ws in old.items()}
            proxy = math.exp(math.fsum(weight*math.log(r["model"]/r["old"])/6
                                       for arr in d.values() for weight,r in zip(W,arr,strict=True)))
            summary[key] = {"time_factor":proxy, **{
                n: proxy*math.prod((65536+size[t])/(65536+OLD[t]) for t in TGT)**.25
                for n,size in sizes.items()}}
            if style == "scheduled":
                print(mode, "max Typical mass", [d[TGT[0]+"/"+f][0]["hit_mass_capacity"] for f in FN])
            print(key, [round(v,6) for v in summary[key].values()])
    dump("budget.json",{"start":start,"finish":stamp(), "script_sha256":digest(Path(__file__).read_bytes()),
          "input_sha256":{n:digest(v) for n,v in raws.items()}, "archive_sha256":ZIP_SHA,
          "source_50_sha256":REF, "trace_sha256":trace, "old_bytes":OLD, "table":DATA, "text":TEXT,
          "paired_words":sum(len(ws) for ws in old.values()),"size_scenarios":sizes,
          "groups":["typical","wide","uniform"], "powers":W, "cost_hit_miss_outside":costs,
          "scope":"Historical development grid only. Hard and tail fixed. Miss and outside always add "
                  "same-word #50 body. Optimistic independent choices per group/target/lane and stratum, "
                  "constant mass density and cost per historical cell. No claimed compiled fallback or S.",
          "summary":summary,"details":groups})


if __name__=="__main__":
    main()
