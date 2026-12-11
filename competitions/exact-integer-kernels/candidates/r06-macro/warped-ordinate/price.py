"""Optimistic same-word billing in the fixed historical development proxy."""
from collections import defaultdict
import json
import math
from pathlib import Path
import sys
from natural import HERE, N, S, FN, dump, sha, stamp

# Reuse only the earlier loader/checker for the two historical development members.
DEV=HERE.parent/"bitstream-engine"
PINS={"budget.py":"d8a1207bff986a337458e1c8b4e875bd3da15aa3a7620fffbc607d9e125e3fd6",
      "screen.py":"ff87b2de7a5bdb5b77b6e05574c145dbb32a260d8703eb6119ff78c79875cb81"}
assert all(sha((DEV/p).read_bytes())==h for p,h in PINS.items())
sys.dont_write_bytecode=True
sys.path.insert(0,str(DEV))
import budget as dev
sys.path.pop(0)

ISA=dev.TGT
SCHED=dict(zip(ISA,((27,24,6),(28,26,7))))
FRONT=dict(zip(ISA,(1376+648,1376+372)))
CELL=N//64
SIZES={"front_only":FRONT,"hypothetical_4KiB":dict.fromkeys(ISA,4096),
       "hypothetical_8KiB":dict.fromkeys(ISA,8192),
       "full_overlay":{t:dev.OLD[t]+FRONT[t] for t in ISA}}


def price(words,g,fee,caps):
    hit,miss,outside=fee
    old=base=0.
    bins=defaultdict(list)
    for w,(cost,p) in words.items():
        b=w&-N
        old+=cost*p[g]
        if b in caps:
            base+=(cost+miss)*p[g]
            bins[b].append(((cost+miss-hit)*p[g],p[g],(w-b)//CELL))
        else:
            base+=(cost+outside)*p[g]
    assert bins.keys()==caps.keys()
    saving=capacity=0.
    for b,cells in bins.items():
        assert {k for _,_,k in cells}==set(range(64))
        for field in (0,1):
            left=caps[b]
            for delta,m,_ in sorted(cells,key=lambda x:-x[field]):
                used=min(left,CELL)
                if field==1:
                    capacity+=m*used/CELL
                else:
                    saving+=max(0.,delta)*used/CELL
                left-=used
            assert left==0
    return {"old":old,"model":base-saving,"mass_upper":capacity}


def main():
    start=stamp()
    old,digest=dev.history()
    raw={n:(HERE/n).read_bytes() for n in ("screen.json","closure.json","LEDGER.md")}
    scr,proof=map(json.loads,(raw["screen.json"],raw["closure.json"]))
    assert proof["guard_s5_hits_max"]==0 and proof["inputs_sha256"]["screen.json"]==sha(raw["screen.json"])
    scenarios={"all":None,"free_s0_13":0,"free_s5":1,"zero_s0_13":2,"zero_s5":3}
    costs={"scheduled":SCHED,"pay_hit_only":{t:(SCHED[t][0],0,0) for t in ISA},
           "free_front":dict.fromkeys(ISA,(0,0,0))}
    results,details={},{}
    for mode,i in scenarios.items():
        caps={f:{} for f in FN}
        for row in scr["lanes"]:
            h=N if i is None else 0 if i==3 else row["hits_max"][i]
            caps[row["function"]][int(row["base"],16)]=h
        for style,fees in costs.items():
            key=mode+"/"+style
            details[key]=record={t+"/"+f:[price(words,g,fees[t],caps[f]) for g in range(3)]
                                 for (t,f),words in old.items()}
            time=math.exp(math.fsum(p*math.log(g["model"]/g["old"])/6
                    for scores in record.values() for p,g in zip(dev.W,scores,strict=True)))
            results[key]={"time_ratio":time,**{name:time*math.prod(
                (65536+size[t])/(65536+dev.OLD[t]) for t in ISA)**.25 for name,size in SIZES.items()}}
            print(key,[round(v,6) for v in results[key].values()])
            if style=="scheduled":
                print("Typical cap",[round(record[ISA[0]+"/"+f][0]["mass_upper"],6) for f in FN])
    assert abs(results["zero_s5/free_front"]["time_ratio"]-1.)<1e-11
    dump("price.json",{"start":start,"finish":stamp(),"script_sha256":sha(Path(__file__).read_bytes()),
        "loader_pins":PINS,"files_sha256":{p:sha(b) for p,b in raw.items()},
        "archive_sha256":dev.ZIP_SHA,"trace_sha256":digest,"source50_sha256":dev.REF,
        "target_pairs":sum(len(ws) for ws in old.values()),"fees_hit_miss_outside":costs,
        "reference_bytes":dev.OLD,"scenarios_bytes":SIZES,"weights_typ_wide_uniform":dev.W,
        "scope":"Development strata only. Hard and tail fixed. Old same-word #50 cost paid on every "
        "failed or outside word. Gift independent greedy hit allocation per group/target/stratum "
        "under each signed binade's cap. Hand schedule and hypothetical sizes, not official score.",
        "ratios":results,"groups":details})


if __name__=="__main__":
    main()
