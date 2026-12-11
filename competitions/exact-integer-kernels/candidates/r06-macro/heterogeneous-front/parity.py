"""Q8 even-increment counterexample, independent of the signed-word lift."""
from collections import Counter
import gzip
import json
import math
from pathlib import Path
import struct

from audit import certify_word
import budget as b
from scan import HERE,digest,dump


def audit():
    proof=json.loads((HERE/"natural.json").read_bytes())
    cost=json.loads((HERE/"budget.json").read_bytes())
    core=json.loads((HERE/"audit.json").read_bytes())
    assert digest((HERE/"natural.json").read_bytes())==core["natural_json_sha256"]==cost["natural_sha256"]
    assert digest((HERE/"budget.json").read_bytes())==core["budget_json_sha256"]
    assert len(proof["rows"])==432
    z=(HERE/"natural.u32le.gz").read_bytes()
    raw=gzip.decompress(z)
    assert digest(z)==proof["gzip_sha256"] and digest(raw)==proof["raw_sha256"]
    assert len(raw)==4*proof["native_calls"]
    allowed={(r["function"],int(v["base"],16)):v for r in proof["rows"] for v in r["halves"]}
    assert len(allowed)==864 and sum(v["q8_possible"] for v in allowed.values())==168
    vv={}
    for j,r in enumerate(proof["rows"]):
        f=r["function"]
        base=int(r["base"],16)
        words=struct.unpack_from("<4096I",raw,j*16384)
        for i in range(1024):
            hh=base+((i>>9)<<19)
            if not allowed[f,hh]["q8_possible"]:
                continue
            for l,k,x in ((0,2,0),(1,3,511)):
                a,d=words[4*i+l],words[4*i+k]
                if (a^d)&1:
                    w0=base+(i<<10)+x
                    certify_word(f,w0,a)
                    certify_word(f,w0+512,d)
                    vv[f,hh]={"inputs":[f"{w0:08x}",f"{w0+512:08x}"],
                              "exact_RNE":[f"{a:08x}",f"{d:08x}"],
                              "raw_word_difference":d-a,"prior_Q8_A_range":allowed[f,hh]["q8_A_range"]}
                    allowed[f,hh]={**allowed[f,hh],"q8_possible":False}
                    break
    left=Counter(f+("-" if n>>31 else "+") for (f,n),v in allowed.items() if v["q8_possible"])
    assert len(vv)==140 and left=={"tanh+":14,"tanh-":14}
    w=vv["exp",0x3dd80000]
    assert w["inputs"]==["3dd801ff","3dd803ff"] and w["exact_RNE"]==["3f8e3cf8","3f8e3d1b"]
    assert w["raw_word_difference"]==35 and w["prior_Q8_A_range"]==[18,18]
    fp=HERE.parent/"footprint-budget/result.json"
    assert digest(fp.read_bytes())=="839eb3161125cfdddd604e1a2cef224382dcb1ed1a1ffb3c872472e23ae61bf8"
    assert b.BASE_BYTES==json.loads(fp.read_bytes())["base_total_linked_bytes"]==cost["reference_size"]
    old,trace=b.load_dev()
    assert trace==cost["development_raw_sha256"] and sum(map(len,old.values()))==40368
    ratios={}
    for style in b.STYLES:
        total=math.exp(math.fsum(
            b.WGT[g]*math.log(q["model_changed"]/q["baseline"])/6
            for (t,f),words in old.items() for g in range(3)
            for q in [b.select(t,f,g,words,allowed,"q8_possible",style)]))
        ratios[style]={k:total*math.prod(((65536+n)/(65536+b.BASE_BYTES[t]))**.25 for t,n in z.items())
                       for k,z in cost["scenario_sizes"].items()}
    return {"driver_sha256":digest(Path(__file__).read_bytes()),
            "upstream_sha256":{n:digest((HERE/n).read_bytes()) for n in ("natural.json","natural.u32le.gz","budget.json","audit.json")},
            "footprint_receipt_sha256":digest(fp.read_bytes()),
            "extra_vetoed_halves":len(vv),"total_vetoed_halves":836,"remaining_by_projection":dict(left),
            "independent_RNE_words_for_extra_vetoes":2*len(vv),
            "examples":{f+"/"+f"{n:08x}":x for (f,n),x in vv.items()},
            "reprice_same_graph_and_size":ratios,
            "scope":"Q8 only, constant high-tail correction per block, single final shift 8. No new candidate, timing, scoring or lower bound on a different graph."}


if __name__=="__main__":
    x=audit()
    dump("parity.json",x)
    print("PASS",x["total_vetoed_halves"],x["remaining_by_projection"])
    print(x["reprice_same_graph_and_size"])
