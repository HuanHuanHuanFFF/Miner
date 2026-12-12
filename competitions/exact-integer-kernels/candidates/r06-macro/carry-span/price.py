"""Charge full historical exp body on every failed/outer call. Isolate the seam term."""
import gzip
import json
import math
from pathlib import Path
import struct
from design import HERE,LO,HI,N,S,M,src,sha,dump,stamp


def main():
    start=stamp()
    old,dev,pins=src.host.history()
    m=(HERE/"measure.json").read_bytes()
    doc=json.loads(m)
    assert all(sha((HERE/k).read_bytes())==h for k,h in doc["files"].items())
    data={w:(y,a,r,t) for w,y,a,r,t in struct.iter_unpack("<5I",
                          gzip.decompress((HERE/"trace.u32le.gz").read_bytes()))}
    seams={i for i,w,e in doc["seams"]}
    sizes={t:sum(doc["targets"][t]["sizes"].values()) for t in dev.TGT}
    result={}
    for mode in ("dev","volume"):
        out={}
        time,free=1.,1.
        for ti,t in enumerate(dev.TGT):
            ws=old[t,"exp"]
            rates={k:int(next(iter(h))) for k,h in doc["targets"][t]["costs"].items() if len(h)==1}
            assert len(rates)==3
            bins={e:dict(ref=0.,new=0.,hits=0.,seams=0.,seam_extra=0.,other_extra=0.,n=0)
                  for e in range(-1,3)}
            full,local={},{}
            for w,(cost,prob) in ws.items():
                y,c,r,th=data[w]
                assert (r,th)[ti]==rates["out" if c==0 else "miss" if c==1 else "hit"]
                if not c:
                    full[w]=rates["out"]+cost
                    local[w]=cost
                    continue
                idx=(w-LO)>>17
                if mode=="dev":
                    accept=int(c>=2)
                    seam=int((HI-w)//N in seams)
                else:
                    accept=doc["hits"][idx]/131072
                    seam=sum((4095-i)//16==idx for i in seams)/16
                assert accept+seam<=1
                extra=rates["miss"]+cost-rates["hit"]
                full[w]=local[w]=rates["hit"]+(1-accept)*extra
                b=bins[w//M-383]
                b["ref"]+=cost
                b["new"]+=full[w]
                b["hits"]+=accept
                b["seams"]+=seam
                b["seam_extra"]+=seam*extra
                b["other_extra"]+=(1-accept-seam)*extra
                b["n"]+=1
            assert all(b["n"]==64 for b in bins.values())
            means={name:sum(b[name] for b in bins.values())/256 for name in
                   ("ref","new","hits","seams","seam_extra","other_extra")}
            scores=[]
            for g,k in enumerate(dev.W):
                ref=math.fsum(c*p[g] for c,p in ws.values())
                paid=math.fsum(full[w]*p[g] for w,(c,p) in ws.items())
                loose=math.fsum(local[w]*p[g] for w,(c,p) in ws.items())
                time*=(paid/ref)**(k/6)
                free*=(loose/ref)**(k/6)
                scores.append([ref,paid,loose])
            out[t]={"bins":bins,"means":means,"exp_scores_typ_wide_uniform":scores}
            print(mode,t,means,[(round(b["ref"]/64,3),round(b["new"]/64,3)) for b in bins.values()])
        factor=math.prod((65536+dev.OLD[t]+sizes[t])/(65536+dev.OLD[t]) for t in dev.TGT)**.25
        result[mode]={"targets":out,"free_outside_and_extra_bytes":free,
                      "instruction_only":time,"overlay":factor*time}
        print(mode,time,free,time*factor)
    dump("price.json",{"start":start,"finish":stamp(),"script":sha(Path(__file__).read_bytes()),
         "sources":pins,"measure":sha(m),"probe":sizes,"old":dev.OLD,
         "overlay_bytes":{t:sizes[t]+dev.OLD[t] for t in dev.TGT},
         "scope":"Only exp changes. Dev = actual paired grid words. Volume = exact stratum hit counts, "
         "old cost and mass fixed per 131072-word stratum; no hidden corpus. Hard and tail unchanged. "
         "All refusals pay full historical body after probe to marker, transfer beyond marker free.",
         "result":result})


if __name__=="__main__":
    main()
