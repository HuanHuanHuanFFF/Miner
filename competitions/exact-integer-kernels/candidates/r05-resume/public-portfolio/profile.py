"""Paired retired counts of released former winners on a custom binade grid.

Run from the pinned official kit with its Python. No official scoring words,
hard pool, private source or test seed is read. The reported oracle is free
dispatch, free code size, and hard cost one, not an admissible entry.
"""

import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path.cwd()))
from eik.emu import Core
from eik.toolchain import guest_image, sha

FUNCTIONS = ("exp","sigmoid","tanh")
TARGETS = ("rv32im","thumbv6m")
FRAC = 1 << 23


def mass(fn,sgn,e):
    uniform = 1/512
    if not 1 <= e <= 254:
        return (0.0,0.0,uniform)

    def abs_mass(sd):
        a = math.ldexp(1.0,e-127)/(sd*math.sqrt(2))
        return math.erfc(a)-math.erfc(2*a)

    typical = ((0.9 if sgn else 0.1)*abs_mass(3) if fn=="exp" else
               0.5*(0.8*abs_mass(3)+0.2*abs_mass(1)))
    return typical, 1/78 if 96 <= e <= 134 else 0.0, uniform


def word_grid(s,e):
    # Mantissa grid uniform within a binade. The score's Typical density
    # inside that binade is accounted for separately, not approximated by
    # treating most significands in a high-tail binade as equally likely.
    bits = 6 if 96 <= e <= 134 else 2
    n = 1 << bits
    stride = FRAC//n
    for k in range(n):
        r = k*stride + ((0xc9d613*(k+1) + e*0x1daf + s*0x499) & (stride-1))
        yield (s<<31)|(e<<23)|r


def typical_weights(fn,e,sgn,n):
    """Per-stratum Typical probability mass, before output rounding."""
    if not 1<=e<=254:
        return [0.0]*n
    base = math.ldexp(1.0,e-127)
    def abs_mass(sd,j):
        a = base/(sd*math.sqrt(2))
        return math.erfc(a*(1+j/n))-math.erfc(a*(1+(j+1)/n))
    return [
        ((0.9 if sgn else 0.1)*abs_mass(3,j) if fn=="exp" else
         0.5*(0.8*abs_mass(3,j)+0.2*abs_mass(1,j)))
        for j in range(n)
    ]


def fetch(spec,base,dest):
    paths = {"50": base}
    for i,h in spec["sources"].items():
        if i!="50":
            o = dest/f"public-{i}.c"
            subprocess.run(["curl","--fail","--silent","--show-error","--location",
                            "--retry","2","--max-time","30",
                            spec["source_endpoint"].format(id=i),
                            "--output",str(o)],check=True)
            paths[i]=o
        assert sha(paths[i])==h, (i,sha(paths[i]),h)
    return paths


def function_stats(loaded,target,fn,out):
    def weighted(cost,typ,wide,uniform):
        return cost*typ, cost*wide, cost*uniform
    names = list(loaded)
    real = {i: [0.0]*3 for i in names}
    oracle = [0.0]*3
    grid_oracle_winner = {i:0 for i in names}
    returned = 0
    region_deltas = []
    for sign in (0,1):
        for e in range(256):
            words = list(word_grid(sign,e))
            typical,wide,uniform = mass(fn,sign,e)
            weights = typical_weights(fn,e,sign,len(words))
            assert abs(sum(weights)-typical) < 5e-16
            wide,uniform = (v/len(words) for v in (wide,uniform))
            binade = {i:0 for i in names}
            for w,typ in zip(words,weights,strict=True):
                ref,base = loaded["50"].call(fn,w)
                cost = {"50":base}
                for i,core in loaded.items():
                    if i!="50":
                        v,n = core.call(fn,w)
                        assert v==ref,(target,fn,i,f"{w:08x}",f"{ref:08x}",f"{v:08x}")
                        cost[i]=n
                best=min(cost,key=lambda i:(cost[i],i!="50",i))
                raw=[target,fn,f"{w:08x}",f"{ref:08x}",cost]
                out.write(json.dumps(raw,separators=(",",":")).encode("ascii")+b"\n")
                grid_oracle_winner[best] += 1
                returned += 1
                for j,weighted_unit in enumerate(weighted(cost[best],typ,wide,uniform)):
                    oracle[j] += weighted_unit
                for i,n in cost.items():
                    binade[i] += n
                    for j,weighted_unit in enumerate(weighted(n,typ,wide,uniform)):
                        real[i][j] += weighted_unit
            if min(binade.values()) < binade["50"]:
                best=min(binade,key=lambda i:(binade[i],i))
                region_deltas.append({
                    "negative":bool(sign),"biased_exponent":e,
                    "best":best,"baseline_mean":binade["50"]/len(words),
                    "best_mean":binade[best]/len(words),"typical_mass":typical,
                })
    return {"words":returned,"weighted_group_order":["typical","wide","uniform"],
            "per_source":real,"free_per_word_oracle":oracle,"oracle_winner_counts":grid_oracle_winner,
            "signed_binades_with_lower_grid_mean":region_deltas}


def combine(lanes,key):
    # Hard min=1, size=0, tail=1. Raw group exponents are not renormalized.
    logs = [sum(w*math.log(n) for w,n in zip((.55,.30,.05),key(lane),strict=True))
            for lane in lanes]
    return math.exp(sum(logs)/len(logs))


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("base",type=Path)
    ap.add_argument("out",type=Path)
    opts=ap.parse_args()
    spec=json.loads((HERE/"manifest.json").read_bytes())
    assert subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()==spec["kit_pin"]
    result={"scope":"custom diagnostic only; no score corpus, hard or seed; optimistic score proxy hard 1, size 0",
            "kit":spec["kit_pin"],"source_sha256":spec["sources"],"targets":{}}
    raw=opts.out.with_suffix(".jsonl.gz")
    with tempfile.TemporaryDirectory(prefix="eik-public-") as td:
        sources=fetch(spec,opts.base.resolve(),Path(td))
        with raw.open("wb") as f,gzip.GzipFile(fileobj=f,filename="",mtime=0,mode="wb") as gz:
            for target in TARGETS:
                images={i:guest_image(path,target) for i,path in sources.items()}
                cores={i:Core(img,target) for i,img in images.items()}
                result["targets"][target]={
                    "image_sha256":{i:sha(img) for i,img in images.items()},
                    "lanes":{fn:function_stats(cores,target,fn,gz) for fn in FUNCTIONS},
                }
    lanes=[lane for d in result["targets"].values() for lane in d["lanes"].values()]
    result["optimistic_proxy"]={
        "per_source":{i:combine(lanes,lambda r:r["per_source"][i]) for i in spec["sources"]},
        "free_per_word_oracle":combine(lanes,lambda r:r["free_per_word_oracle"]),
        "free_per_target_function_choice":combine(
            lanes,lambda r:min(r["per_source"].values(),
                              key=lambda a:sum(w*math.log(n) for w,n in zip((.55,.30,.05),a,strict=True)))),
    }
    result["raw_sha256"]=hashlib.sha256(raw.read_bytes()).hexdigest()
    opts.out.write_text(json.dumps(result,indent=2)+"\n",encoding="ascii")
    print(json.dumps({"optimistic_proxy":result["optimistic_proxy"],"raw_sha256":result["raw_sha256"]},indent=2))


if __name__=="__main__":
    main()
