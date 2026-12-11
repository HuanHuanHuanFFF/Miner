"""python -B run.py [--build]; default is in-memory replay + local C temp."""
import json
import sys
from time import monotonic

from synth import HERE, PINS, digest, synthesize
from probe import native, dual
import cost as parent_cost


def main():
    build = sys.argv[1:]==["--build"]
    assert build or len(sys.argv)==1
    start = monotonic()
    def emit(name,payload):
        path = HERE/name
        if not isinstance(payload,bytes):
            payload = (json.dumps(payload,indent=2)+"\n").encode()
        if build:
            path.write_bytes(payload)
        else:
            assert path.read_bytes()==payload,name
    image,bank,design = synthesize()
    emit("bank.inc",bank)
    emit("rows.bin",image)
    emit("design.json",design)
    print("synthesis",design["distinct"],flush=True)
    doc,parent,weights,wsha = parent_cost.load()
    host,trace = native(design,parent)
    host["parent_sources"] = PINS
    emit("check.json",host)
    print("span",host["span"],host["hot_cold"],"pairs",len(trace),flush=True)
    target = dual(image,trace,doc,emit)
    paths = {}
    for f,w,_,level,_,_,rv,_,m0 in trace:
        key = f+":"+str(int(w,16)>>31)+":"+str(level)
        assert paths.setdefault(key,[rv,m0])==[rv,m0]
    assert len(paths)==18
    target["full_fn_sign_level_rv_m0"] = paths
    emit("target.json",target)
    from budget import price
    result = price(trace,target,host,parent,weights,wsha)
    emit("cost.json",result)
    print("ratios",{k:round(v["combined"],6) for k,v in result["proxy"].items()})
    print("necessary",result["bound"])
    names = sorted(p.name for p in HERE.iterdir() if p.is_file() and p.name!="SHA256SUMS")
    emit("SHA256SUMS","".join(digest((HERE/n).read_bytes())+"  "+n+"\n" for n in names).encode())
    print("seconds",round(monotonic()-start,3))


if __name__=="__main__":
    main()
