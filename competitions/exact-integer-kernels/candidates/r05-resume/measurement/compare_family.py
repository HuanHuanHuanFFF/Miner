"""Compare a frozen family on identical inputs in the pinned public runner.

The normal `eik compare` is the primary measurement. This companion only
adds named controls; it never changes the official scorer, kit or inputs.
"""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

BASE_SHA = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
PIN = "5a32428ad4aa23bce737d50a738ace24ddeeed2e"
BOARDS = ("overall","rv32im","thumbv6m")
FUNCTIONS = ("exp","tanh","sigmoid")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def verify_source(repo, recipe):
    relative = Path(recipe["path"])
    assert not relative.is_absolute()
    source = (repo/relative).resolve(strict=True)
    scope = (repo/"competitions/exact-integer-kernels/candidates").resolve(strict=True)
    assert source.is_relative_to(scope) and not (repo/relative).is_symlink()
    assert source.suffix==".c" and sha(source)==recipe["sha256"] and source.stat().st_size<=262144
    recorded = subprocess.check_output(["git","-C",str(repo),"show","HEAD:"+relative.as_posix()])
    assert source.read_bytes()==recorded
    return source


def run(args, logfile):
    with logfile.open("wb") as log:
        subprocess.run([str(x) for x in args],stdout=log,stderr=subprocess.STDOUT,check=True)


def decisions(payload, source_hash, seed):
    m,b=payload["measure"],payload["champions"][BASE_SHA]
    assert payload["seed"]==m["seed"]==b["seed"]==seed
    assert m["sha256"]==source_hash and b["sha256"]==BASE_SHA
    assert m["verdict"]==b["verdict"]=="passed"
    assert m["fingerprint"]==b["fingerprint"] and m["inputs_sha256"]==b["inputs_sha256"]
    for name in ("rv32im","thumbv6m","thumbv7em"):
        a=m["targets"][name]
        assert m["bytes"][name]<=65536 and a["stack"]<=8192 and a["sample"]["mismatches"]==0
    data={"source_sha256":source_hash,"sizes":m["bytes"],"stacks":{t:v["stack"] for t,v in m["targets"].items()},
          "entry_S":{board:m["scores"][board]["S"] for board in BOARDS},
          "base_S":{board:b["scores"][board]["S"] for board in BOARDS},
          "overall_ratio":m["scores"]["overall"]["S"]/b["scores"]["overall"]["S"],
          "passed":m["verdict"],"group_deltas":{}}
    for target in ("rv32im","thumbv6m"):
        fs0=b["targets"][target]["functions"]
        fs1=m["targets"][target]["functions"]
        data["group_deltas"][target] = {
            fn:{k:fs1[fn][k]["mean"]-fs0[fn][k]["mean"] for k in ("typical","wide","hard","uniform")}
            | {"hard_p999": fs1[fn]["hard"]["p999"]-fs0[fn]["hard"]["p999"]} for fn in FUNCTIONS
        }
    return m["inputs_sha256"],m["fingerprint"],data


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("repo",type=Path)
    ap.add_argument("plan",type=Path)
    ap.add_argument("base",type=Path)
    ap.add_argument("primary_report",type=Path)
    ap.add_argument("output",type=Path)
    ap.add_argument("seed",type=int)
    args=ap.parse_args()
    assert 0<=args.seed<1<<32 and sha(args.base)==BASE_SHA
    assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==PIN
    plan=json.loads(args.plan.read_bytes())
    assert plan["kit_pin"]==PIN
    entries=[plan["primary"],*plan["controls"]]
    labels=[r["label"] for r in entries]
    assert len(set(labels))==len(labels) and len(entries)<=5 and "base" not in labels
    assert all(re.fullmatch(r"[a-z][a-z0-9-]{1,23}",name) for name in labels)
    sources=[verify_source(args.repo.resolve(),logical) for logical in entries]
    out=args.output.resolve()
    out.mkdir(parents=True,exist_ok=False)
    expected_inputs,expected_kit=None,None
    summary={}
    for logical,src in zip(entries,sources,strict=True):
        label,h=logical["label"],logical["sha256"]
        chosen=out/f"{label}.c"
        shutil.copyfile(src,chosen)
        logical_report=out/f"{label}-compare.json"
        if logical is plan["primary"]:
            shutil.copyfile(args.primary_report,logical_report)
        else:
            run([sys.executable,"-m","eik","check",chosen],out/f"{label}-check.log")
            command=[sys.executable,"-m","eik","compare",chosen,"--seed",args.seed]
            for board in BOARDS:
                command+=["--champion",f"{board}={args.base.resolve()}"]
            run(command+["--out",logical_report],out/f"{label}-compare.log")
        inputs,kit,decision=decisions(json.loads(logical_report.read_bytes()),h,args.seed)
        if expected_inputs is None:
            expected_inputs,expected_kit=inputs,kit
        assert inputs==expected_inputs and kit==expected_kit
        assert not summary or decision["base_S"]==next(iter(summary.values()))["base_S"]
        summary[label]=decision|{"raw_compare_sha256":sha(logical_report)}
    copy = out/"family-plan.json"
    shutil.copyfile(args.plan,copy)
    result={"scope":"post-freeze research comparison vs published #50; sample checks only; not proof of legality or a #56 comparison",
            "inputs_sha256":expected_inputs,"seed":args.seed,"kit":PIN,
            "plan_sha256":sha(copy),"entries":summary}
    text=json.dumps(result,indent=2)+"\n"
    (out/"family-summary.json").write_text(text,encoding="ascii",newline="\n")
    print(json.dumps({n:d["entry_S"] for n,d in summary.items()},indent=2))


if __name__=="__main__":
    main()
