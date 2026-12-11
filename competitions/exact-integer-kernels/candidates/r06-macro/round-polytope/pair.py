"""Frozen same-input cost replays against two public, seedless development grids."""
from collections import defaultdict
import gzip
import json
import statistics

from common import HERE, tools, SHA, W
from tiles import FN, MODE, BASE_OFF, TILES, N, hx, emit


def main():
    start=tools.stamp()
    r=json.loads((HERE/"tiles.json").read_bytes())
    old=tools.R05/"measurement/run-48749518373/eik-r03-90m-48749518373"
    path=old/"r05-wide-profile.jsonl.gz"
    raw=path.read_bytes()
    meta=json.loads(path.with_suffix("").with_suffix(".json").read_bytes())
    assert meta["schema"]=="EIK-r04-exponent-grid-v1" and not meta["mismatches"]
    assert SHA(raw)==meta["raw_sha256"] and meta["source_sha256"]["base"]==tools.HASH["#50"]
    env=(old/"environment.txt").read_bytes()
    commit=[x.decode().split("=",1)[1] for x in env.splitlines() if x.startswith(b"repo_commit=")]
    cases=defaultdict(dict)
    for row in gzip.decompress(raw).splitlines():
        a,f,e,s,w,d=json.loads(row)
        x=int(w,16)
        if a not in tools.ARCH or e not in (-2,0,2) or not BASE_OFF<=x&(W-1)<BASE_OFF+TILES*N:continue
        assert (x>>31)==s and ((x>>23)&255)-127==e
        v,n=d["base"]
        cases[a,f][x]=(v,n,"r05-wide")
    raw=tools.HISTORY.read_bytes()
    assert SHA(raw)==tools.HASH["history"]
    for row in gzip.decompress(raw).splitlines():
        a,f,w,v,d=json.loads(row)
        x=int(w,16)
        if not BASE_OFF<=x&(W-1)<BASE_OFF+TILES*N:continue
        if ((x>>23)&255)-127 not in (-2,0,2):continue
        if x in cases[a,f]:
            assert cases[a,f][x][:2]==(int(v,16),d["50"])
        else:
            cases[a,f][x]=(int(v,16),d["50"],"portfolio")
    isa=tools.load_isa()
    out={}
    for p, exps in MODE.items():
        z=r["variants"][str(p)]
        inc=[rec["row"] for rec in z["solves"]]
        c,ir=emit(inc,p,z["verified_one_low_mul_per_Horner_stage_where_true"])
        assert SHA(c.encode("ascii"))==z["c_sha256"] and SHA(ir.encode("ascii"))==z["IR_sha256"]
        tiny=[]
        for a in tools.ARCH:
            obj,_=tools.target_obj(isa,ir,a)
            assert SHA(obj)==z["targets"][a]["ELF_sha256"]
            call=getattr(isa,tools.ARCH[a][3])
            for fn in FN:
                pc,image,*rest=isa.image(obj,"rp_"+fn)
                for w,(want,old_n,v) in sorted(cases[a,fn].items()):
                    if ((w>>23)&255)-127 not in exps: continue
                    new,n=call(pc,image,w)
                    assert new==want and n>old_n,(p,a,fn,hx(w),hx(new),hx(want),n,old_n)
                    tiny.append([a,fn,hx(w),hx(want),old_n,n,v])
        out[str(p)]={"n":len(tiny),"all_new_slower":True,"pair":[*tiny],
                      "max_increase":max(x[5]-x[4] for x in tiny),
                      "min_increase":min(x[5]-x[4] for x in tiny)}
    result={"start":start,"end":tools.stamp(),"seed":None,
            "driver_sha256":SHA((HERE/"pair.py").read_bytes()),
            "tiles_receipt_sha256":SHA((HERE/"tiles.json").read_bytes()),
            "old_source_sha256":tools.HASH["#50"],
            "r05_wide_gzip_sha256":meta["raw_sha256"],
            "r05_wide_commit":commit[0] if commit else None,
            "fixed_reference_kit":r["kit"],
            "scope":"exact same word, frozen coefficients, historical kit #50 vs local companion LLVM. "
                    "Tiny demonstration only; do not infer aggregate gains or use as a holdout.",
            "degrees":out}
    (HERE/"same-input.json").write_bytes((json.dumps(result,indent=2)+"\n").encode("ascii"))
    print({p:(s["n"],s["min_increase"],s["max_increase"]) for p,s in out.items()})


if __name__=="__main__":
    main()
