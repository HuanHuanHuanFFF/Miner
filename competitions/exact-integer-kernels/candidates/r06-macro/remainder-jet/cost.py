"""Price the diagnostic by complete discrete paths and a separate extension scenario."""
from hashlib import sha256
import gzip
from importlib import util
import json
import math

from check import HERE, ARCH, FN, dev, design, sha, save


def load():
    data = json.loads((HERE/"target.json").read_bytes())
    assert data["host_sha256"] == sha("check.json") and data["driver_sha256"] == sha("target.py")
    assert all(sha(n) == v for a in data["targets"].values() for d in a["depth"].values()
               for n,v in d["files"].items())
    assert data["trace_sha256"] == sha("trace.jsonl.gz")
    raw = gzip.decompress((HERE/"trace.jsonl.gz").read_bytes())
    assert sha256(raw).hexdigest() == data["plain_sha256"]
    rows = [json.loads(r) for r in raw.splitlines()]
    keyed = {(r[0],int(r[1],16)):r for r in rows}
    assert len(keyed) == len(rows) == data["rows"]
    p = HERE.parent/"central-budget/screen.py"
    assert sha(p) == "aa275c653fbbf93dbae82e57238cb63612eecc4dd77358756fb59b6e1543260a"
    spec = util.spec_from_file_location("density",p)
    m = util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return data, keyed, m, sha(p)


def run():
    data, keyed, m, msha = load()
    original, meta = dev()
    size50 = [18960,20500]
    sections = lambda arch,k: sum(data["targets"][arch]["depth"][str(k)]["sections"].values())
    sizes = {f"add_{k}": [s+sections(a,k) for a,s in zip(ARCH,size50)] for k in (1,2,3)}
    sizes["free_outside"] = [8192,8192]
    sizes["extend_8k"] = [8192,8192]
    sizes["extend_gift"] = [8192,8192]
    sizes["extend_min_zero_size"] = [0,0]
    lanes = {}
    dom = {}
    for ix,arch in enumerate(ARCH):
        for f,name in enumerate(FN):
            key = arch+"/"+name
            j = 5+ix*4
            table = original[arch,name]
            points = [keyed[name,k] for k in table]
            assert all(r[2] and r[j+3] == n and int(r[4],16) == y
                       for r,(y,n) in zip(points,table.values()))
            values = [(w,n) for w,(_,n) in table.items()]
            w = m.measure(m.strata(values),name,lambda f,s: None)
            def means(costs):
                return [math.fsum(w[:,i]*costs) for i in range(3)]
            old = means([r[j+3] for r in points])
            assert all(abs(x-y) < 3e-11 for x,y in
                       zip(old,meta["targets"][arch]["lanes"][name]["per_source"]["50"][:3]))
            used = [r for r in points if r[3]]
            actual = {"old":old}
            for n in (1,2,3):
                actual[f"add_{n}"] = means([r[j+n-1]+(0 if 0 < r[3] <= n else r[j+3]) for r in points])
            actual["free_outside"] = means([r[j+2] if r[3] else r[j+3] for r in points])
            paths = data["targets"][arch]["depth"]["3"]["path_prices"]
            prices = [paths[name+":"+str(k)]["min"] for k in range(4)]
            ranges = [(paths[name+":"+str(k)]["min"],paths[name+":"+str(k)]["max"]) for k in range(4)]
            p = json.loads((HERE/"check.json").read_bytes())["full_span_hot_cold_last"]
            costs = [sum(c*q for c,q in zip(p[name+s],prices[1:]))/(1<<22) for s in ("+","-")]
            def extend(t,kind):
                ww = int(t[1],16)
                if 122 <= ((ww >> 23) & 255) < 131:
                    return costs[ww>>31] if kind != "min_zero_size" else prices[1]
                return t[j+3]+(prices[0] if kind == "8k" else 0)
            for k in ("8k","gift","min_zero_size"):
                actual["extend_"+k] = means([extend(t,k) for t in points])
            lanes[key] = actual
            dom[key] = {"matched":len(used), "full_faster":sum(r[j+2] < r[j+3] for r in used),
                        "old_mean":sum(r[j+3] for r in used)/len(used),
                        "full_mean":sum(r[j+2] for r in used)/len(used),
                        "path_ranges":ranges, "min_each_path_actual_frequencies":costs,
                        "grid_hit_mass":means([int(bool(t[3])) for t in points])}
    ratios = {}
    for scenario,ss in sizes.items():
        size = math.prod((65536+a)/(65536+b) for a,b in zip(ss,size50))**.25
        inst = math.prod((p[scenario][i]/p["old"][i])**(weight/6)
                         for p in lanes.values() for i,weight in enumerate((.55,.30,.05)))
        ratios[scenario] = {"instructions":inst,"size":size,"combined":size*inst}
    return {"driver_sha256":sha("cost.py"),"weights_sha256":msha,"input_sha256":sha("target.json"),
            "guarded_and_terminal_distinct_charts":design()["total"][:2], "paired":dom,
            "scenarios":"add_n: charge diagnostic depth n through return plus historical old price on failure, add probe bytes; free_outside: entire 8KiB, band uses actual depth 3, rest unchanged; extend_8k: grant same per-sign stage frequencies and cheapest paths to [-5,4) exponents, cheapest miss prefix outside; extend_gift: same but free outside; extend_min_zero_size: hot min everywhere central, free outside and 0B entire. All hold Hard and tail at old ratios.",
            "proxy":ratios, "size_bytes":sizes,"ordered_groups":["typical","wide","uniform"],
            "means":lanes}


if __name__ == "__main__":
    out = run()
    save("cost.json",out)
    print({k:round(v["combined"],6) for k,v in out["proxy"].items()})
    for k,v in out["paired"].items():
        print(k,v["full_faster"],v["matched"],v["old_mean"],v["full_mean"],v["path_ranges"])
