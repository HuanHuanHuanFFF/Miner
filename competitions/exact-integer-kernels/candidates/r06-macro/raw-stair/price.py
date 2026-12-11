"""Full same-word cost and break-even on the signed natural ablation."""
import gzip
import json
import math
from pathlib import Path
import struct
from bank import HERE,FN,S,START,M,stamp,sha,dump
from host import history


def main():
    start=stamp()
    old,dev,pins=history()
    raw=(HERE/"target.json").read_bytes()
    doc=json.loads(raw)
    flow=(HERE/"target.u32le.gz").read_bytes()
    assert sha(flow)==doc["trace"]
    rows={(FN[r[0]],r[1]):r for r in struct.iter_unpack("<9I",gzip.decompress(flow))}
    bill={}
    summary={}
    for neg in (0,1):
        mode="negative" if neg else "paired"
        instruction=inside=1.
        sizes={}
        for t in dev.TGT:
            name=t+"-"+mode
            col=doc["columns"].index(name)
            sizes[t]=sum(doc["cases"][name]["sizes"].values())
            for f in FN:
                ws=old[t,f]
                flag={w:rows[f,w][3+neg] for w in ws}
                cost={w:rows[f,w][col] for w in ws}
                total={w:cost[w]+(c if flag[w]<2 else 0) for w,(c,p) in ws.items()}
                groups=[]
                for g,weight in enumerate(dev.W):
                    ref=math.fsum(p[g]*c for w,(c,p) in ws.items())
                    paid=math.fsum(p[g]*total[w] for w,(c,p) in ws.items())
                    skip=math.fsum(p[g]*(total[w] if flag[w] else c) for w,(c,p) in ws.items())
                    instruction*=(paid/ref)**(weight/6)
                    inside*=(skip/ref)**(weight/6)
                    groups.append([ref,paid,skip])
                split={}
                for s in ((S,) if neg else (0,S)):
                    dw=[w for w in ws if START+s<=w<START+s+M]
                    hit=[w for w in dw if flag[w]>1]
                    miss=[w for w in dw if flag[w]==1]
                    assert len(dw)==64==len(hit)+len(miss)
                    ref=sum(ws[w][0] for w in dw)
                    lost=sum(total[w] for w in miss)
                    k=f+("-" if s else "+")
                    r=split[k]={"hits":len(hit),"cheaper":sum(cost[w]<ws[w][0] for w in hit),
                            "mean_hit":sum(cost[w] for w in hit)/len(hit),
                            "mean_old_on_hits":sum(ws[w][0] for w in hit)/len(hit),
                            "old":ref,"miss_with_old":lost,"new":sum(total[w] for w in dw),
                            "break_even_hit_with_measured_misses":(ref-lost)/len(hit)}
                    if neg: print(t,k,r)
                bill[name+"/"+f]={"groups":groups,"detail":split}
        overlay={t:dev.OLD[t]+sizes[t] for t in dev.TGT}
        summary[mode]={"new_bytes":sizes,"added_to_old":overlay,
                "no_extra_outside_or_size":inside,"time":instruction,
                "all_8KiB":instruction*math.prod(73728/(65536+dev.OLD[t]) for t in dev.TGT)**.25,
                "stacked":instruction*math.prod((65536+overlay[t])/(65536+dev.OLD[t]) for t in dev.TGT)**.25}
    dump("price.json",{"start":start,"finish":stamp(),"driver":sha(Path(__file__).read_bytes()),
         "target":sha(raw),"development":pins,"targets_old_bytes":dev.OLD,"weights":dev.W,
         "scope":"All #50 dev non-hits add full same-word cost after return marker; no transfer charge. "
         "Historical groups only, Hard and tail unchanged, no claimed linked score.",
         "columns":"each group typical,wide,uniform: old, new incl outside, new outside gratis",
         "summary":summary,"details":bill})
    print(summary)


if __name__=="__main__":
    main()
