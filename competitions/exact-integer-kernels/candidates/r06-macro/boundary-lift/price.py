"""Same-word developmental proxy and the price of replacing a cold handoff."""
import gzip
import json
import math
from pathlib import Path
import struct
from design import HERE, sha, stamp, dump
from host import history


def main():
    start=stamp()
    old,dev,pins=history()
    b=(HERE/"target.json").read_bytes()
    doc=json.loads(b)
    flow=(HERE/"target.u32le.gz").read_bytes()
    assert sha(flow)==doc["trace_sha256"]
    records={r[0]:r for r in struct.iter_unpack("<14I",gzip.decompress(flow))}
    results={}
    cost={}
    for pair in (0,1):
        kind="paired" if pair else "positive"
        for closed in (0,1):
            mode=kind+"-"+("closed" if closed else "hot")
            costs=cost[mode]={}
            size={}
            time,inside=1.,1.
            for t in dev.TGT:
                pos=t+"-"+mode
                size[t]=sum(doc["probes"][pos]["sections"].values())
                idx=doc["columns"].index(pos)
                ws=old[t,"exp"]
                mark={w:records[w][4+pair] for w in ws}
                n={w:records[w][idx] for w in ws}
                allin={w:n[w]+(c if not mark[w] or (not closed and mark[w]==1) else 0)
                       for w,(c,p) in ws.items()}
                cold=[w for w in ws if mark[w]==1]
                hot=[w for w in ws if mark[w]>1]
                dom=hot+cold
                assert len(dom)==64*(1+pair)
                cost0=sum(ws[w][0] for w in dom)
                summary={"domain":len(dom),"hot":len(hot),"cold":len(cold),
                         "old_sum":cost0,"changed_sum":sum(allin[w] for w in dom),
                         "cheaper_in_domain":sum(allin[w]<ws[w][0] for w in dom),
                         "old_cold_sum":sum(ws[w][0] for w in cold),
                         "charged_cold_sum":sum(allin[w] for w in cold),
                         "mean_hot_price_to_break_even_keep_cold":(cost0-sum(allin[w] for w in cold))/len(hot)}
                scores=[]
                for g,exponent in enumerate(dev.W):
                    ref=math.fsum(c*p[g] for c,p in ws.values())
                    paid=math.fsum(allin[w]*p[g] for w,(c,p) in ws.items())
                    paid_inside=math.fsum((allin[w] if mark[w] else c)*p[g] for w,(c,p) in ws.items())
                    time*=(paid/ref)**(exponent/6)
                    inside*=(paid_inside/ref)**(exponent/6)
                    scores.append({"old":ref,"model":paid,"no_extra_outside":paid_inside})
                costs[t]={"central":summary,"groups":scores}
                print(mode,t,summary)
            overlay={t:size[t]+dev.OLD[t] for t in dev.TGT}
            results[mode]={"added":size,"old_plus_probe_bytes":overlay,
                "full_no_extra_bytes":time,
                "full_overlay":time*math.prod((65536+overlay[t])/(65536+dev.OLD[t]) for t in dev.TGT)**.25,
                "gift_extra_dispatch_and_no_extra_bytes":inside,
                "hypothetical_all_8KiB":None if max(size.values())>8192 else
                    time*math.prod((65536+8192)/(65536+dev.OLD[t]) for t in dev.TGT)**.25}
            print(results[mode])
    dump("price.json",{"start":start,"finish":stamp(),"driver":sha(Path(__file__).read_bytes()),
         "target_sha256":sha(b),"sources":pins,"old_bytes":dev.OLD,
         "weights_typical_wide_uniform":dev.W,"summary":results,"details":cost,
         "scope":"Only historical exp dev strata changed. On outside and hot marker use old same-word "
         "cost plus new prefix. Transfer from marker free. No in-domain fallback in closed. Other "
         "two functions, Hard and tail unchanged. Size is .text + .rodata; not official S."})


if __name__=="__main__":
    main()
