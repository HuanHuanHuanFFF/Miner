"""C11 differential and full acceptance population. All writes local."""
import ctypes as ct
import gzip
import json
import os
import platform
import subprocess as sp
from design import HERE, PRE, ARCH, FN, PROBE, S, T, sha, digest, save, build
import check as cc


def run():
    assert cc.HERE==PRE
    # Reuse pinned compiler adapter; direct its temporary build here.
    cc.HERE=HERE
    raw,inc,doc = build()
    assert raw==(HERE/"bank.bin").read_bytes() and inc==(HERE/"bank.inc").read_bytes()
    assert doc==json.loads((HERE/"design.json").read_bytes())
    d,meta = cc.history()
    grid = {(f,w) for f in range(2) for w in d[ARCH[0],f]}
    calls = set(grid)
    counts = [[] for _ in range(4)]
    records = []
    with cc.native() as (lib,tu):
        for p in doc["rows"]:
            g = p["chart"]
            for chart in ([2,3] if g==2 else [g]):
                w=int(p["base"],16)+(S if chart==3 else 0)
                n=ct.c_uint32()
                lib.counts(w,chart//2,ct.byref(n))
                assert (p["kind"]=="active")==bool(n.value)
                counts[chart].append(n.value)
                offsets={-1,0,1,T-1,T,T+1,2*T-2,2*T-1,2*T,*range(0,2*T,4093)}
                if n.value:
                    # Select near-wrap and guard boundary words from a sparse natural grid.
                    best={}
                    A,C,U=[p[z] for z in ("A","C","U")]
                    for v in range(0,2*T,127):
                        t=v-T
                        q=(U+A*t+((((U+C*t)>>16)*t)>>8))%16384
                        for mark in (0,2048,16384):
                            k=mark,q>=mark
                            best[k]=min(best.get(k,(16385,0)),(abs(q-mark),v))
                    offsets.update(v for _,v in best.values())
                calls.update((chart//2,w+i) for i in offsets)
        for f,w in sorted(calls):
            ref=getattr(lib,"eik_"+FN[f])(w)
            if (f,w) in grid:
                assert all(ref==d[a,f][w][0] for a in ARCH)
            y=getattr(lib,PROBE[f])(w)
            assert y in (0,ref) and lib.handoff(w,f)==ref,(f,hex(w),hex(ref),hex(y))
            if (w>>23&255)!=127:
                assert y==0
            records.append([f,w,(f,w) in grid,ref,y])
    assert counts[2]==counts[3]
    data="".join(json.dumps(r,separators=(",",":"))+"\n" for r in records).encode()
    (HERE/"host.jsonl.gz").write_bytes(gzip.compress(data,mtime=0))
    return {"files":{n:sha(n) for n in ("core.c","driver.c","host.py","design.json")},
            "host_tu":tu,"reference":cc.REF,"grid":meta["raw_sha256"],"source50":meta["source_sha256"]["50"],
            "compiler":sp.check_output(["gcc","--version"]).decode().splitlines()[0],"flags":cc.FLAGS,
            "python":platform.python_version(),"cpu":os.environ.get("PROCESSOR_IDENTIFIER","UNKNOWN"),
            "order":"sigmoid+,sigmoid-,tanh+,tanh-","population_words":T*2*512,
            "hit_counts":counts,"all_hits":[sum(a) for a in counts],
            "sampled_exact_words":len(records),"dev_count":len(grid),"wrong":0,
            "closed_handoffs":sum(not r[4] for r in records),"columns":"f w dev exact probe",
            "trace":sha("host.jsonl.gz"),"plain":digest(data)}


if __name__=="__main__":
    d=run()
    save("host.json",d)
    print(d["sampled_exact_words"],d["all_hits"])
