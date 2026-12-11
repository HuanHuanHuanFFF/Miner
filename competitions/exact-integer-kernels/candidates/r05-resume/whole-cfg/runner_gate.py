"""Classify new, post-freeze official #50-paired receipts without tuning code."""
import argparse
import json
from pathlib import Path

from build import HERE, PIN, sha

TARGETS=("rv32im","thumbv6m")
FUNCTIONS=("sigmoid","tanh","exp")
GROUPS=("typical","wide","hard","uniform")
ENGINEERING=0.97
MAJOR_ROUTE=0.90
OUTLINING=0.99


def read(path,kind):
    candidate,record=("entry.c","build.json") if kind=="cfg" else ("prune.c","prune-build.json")
    expected=json.loads((HERE/record).read_text())["entry_sha256"]
    assert sha((HERE/candidate).read_bytes())==expected
    r=json.loads(path.read_bytes())
    m,b=r["measure"],r["champions"][PIN]
    assert m["sha256"]==expected and b["sha256"]==PIN
    assert m["verdict"]==b["verdict"]=="passed"
    assert m["inputs_sha256"]==b["inputs_sha256"] and m["seed"]==b["seed"]
    assert m["fingerprint"]==b["fingerprint"]
    for arm in (*TARGETS,"thumbv7em"):
        assert m["bytes"][arm]<=65536 and m["targets"][arm]["stack"]<=8192
        assert m["targets"][arm]["sample"]["mismatches"]==0
    return m,b


def check(measured,base):
    guard=[]
    ret={}
    for arm in TARGETS:
        am,ab=(z["targets"][arm]["functions"] for z in (measured,base))
        row=ret[arm]={"score_ratio":measured["scores"][arm]["S"]/base["scores"][arm]["S"],
                      "image_bytes":measured["bytes"][arm],"base_bytes":base["bytes"][arm],
                      "function_groups":{}}
        if row["score_ratio"]>1.01:
            guard.append(f"{arm}: board score >1% slower")
        for f in FUNCTIONS:
            row["function_groups"][f]={k:am[f][k]["mean"]/ab[f][k]["mean"] for k in GROUPS}
            for k in ("wide","uniform"):
                x,y=am[f][k]["mean"],ab[f][k]["mean"]
                if x>max(y+0.5,y*1.02):
                    guard.append(f"{arm}:{f}:{k} violates wide/uniform limit")
            if am[f]["hard"]["p999"]>ab[f]["hard"]["p999"]+32:
                guard.append(f"{arm}:{f}:hard p999 grew by >32 retired instructions")
    ratio=measured["scores"]["overall"]["S"]/base["scores"]["overall"]["S"]
    return {"overall_ratio":ratio,"engineering_pass":ratio<=ENGINEERING and not guard,
            "major_route_evidence":ratio<=MAJOR_ROUTE and not guard,"guard_failures":guard,
            "targets":ret}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("full",type=Path)
    p.add_argument("--prune",type=Path)
    a=p.parse_args()
    m,b=read(a.full,"cfg")
    report={"inputs_sha256":m["inputs_sha256"],"scope":"engineering comparison vs #50, not #56 or the fivefold goal",
            "cfg":check(m,b)}
    if a.prune is not None:
        q,r=read(a.prune,"prune")
        assert q["inputs_sha256"]==m["inputs_sha256"] and q["seed"]==m["seed"]
        assert q["fingerprint"]==m["fingerprint"] and r["sha256"]==b["sha256"]
        info=m["scores"]["overall"]["S"]/q["scores"]["overall"]["S"]
        report |= {"prune":check(q,r),"outline_over_prune_ratio":info,
                   "outline_incremental_signal":info<=OUTLINING}
    else:
        report["outline_incremental_signal"]="UNKNOWN: no same-input prune control"
    print(json.dumps(report,indent=2))


if __name__=="__main__":
    main()
