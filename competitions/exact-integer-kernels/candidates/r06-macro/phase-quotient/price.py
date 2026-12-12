"""Paired historical cost and a natural-volume counterfactual using full strata populations."""
import gzip
import json
from pathlib import Path
import math
import struct
from synth import HERE,S,M,BASE,stamp,sha,dump,host,bank


def main():
    start=stamp()
    old,dev,pins=host.history()
    doc=json.loads((HERE/"target.json").read_bytes())
    raw=(HERE/"target.u32le.gz").read_bytes()
    assert sha(raw)==doc["trace"]
    data={(f,w):r for f,w,*r in struct.iter_unpack("<9I",gzip.decompress(raw))}
    pop=json.loads((HERE/"audit.json").read_bytes())["counts"]
    totals={}
    details={}
    for only in (0,1):
        layout="negative" if only else "paired"
        sizes={}
        for volume in (0,1):
            name=layout+("/volume" if volume else "/dev")
            time=free=1.
            for t in dev.TGT:
                key=t+"-"+layout
                idx=doc["columns"].index(key)-2
                probe=doc["cases"][key]
                hist=probe["costs"]
                sizes[t]=sum(probe["sizes"].values())
                def fee(tag):
                    counts=hist[tag]
                    assert len(counts)==1,(tag,counts)
                    return int(next(iter(counts)))
                for f,fn in enumerate(bank.FN):
                    ws=old[t,fn]
                    d={}
                    new={}
                    inside={}
                    for w,(c,p) in ws.items():
                        entry=data[f,w]
                        ok=entry[1+only]
                        inside[w]=ok>0
                        if not ok:
                            new[w]=c+entry[idx]
                            continue
                        cat=fn+("-" if w>=S else "+")
                        h=fee(cat+"hit")
                        r=fee(cat+"miss")
                        assert entry[idx]==(h if ok>1 else r)
                        g=min(f*2+w//S,4)
                        a=pop[g]["hits"][(w%M)>>17]/(1<<17) if volume else int(ok>1)
                        new[w]=h*a+(r+c)*(1-a)
                        z=d.setdefault(cat,{"old":0,"bill":0.,"accepted":0.,"n":0,
                           "hit":h,"miss":r,"faster_accepts":0.})
                        z["old"]+=c
                        z["bill"]+=new[w]
                        z["accepted"]+=a
                        z["n"]+=1
                        z["faster_accepts"]+=a*int(h<c)
                    groups=[]
                    for g,weight in enumerate(dev.W):
                        ref=math.fsum(c*p[g] for w,(c,p) in ws.items())
                        bill=math.fsum(new[w]*p[g] for w,(c,p) in ws.items())
                        loose=math.fsum((new[w] if inside[w] else c)*p[g] for w,(c,p) in ws.items())
                        time*=(bill/ref)**(weight/6)
                        free*=(loose/ref)**(weight/6)
                        groups.append([ref,bill,loose])
                    details[name+"/"+t+"/"+fn]={"groups":groups,"inside":d}
                    if only: print(t,name,fn,[(z["old"],round(z["bill"],3),z["accepted"]) for z in d.values()])
            overlay={t:dev.OLD[t]+sizes[t] for t in dev.TGT}
            totals[name]={"sizes":sizes,"overlay_size":overlay,"time":time,"free_size_and_outside":free,
              "hypothetical_8KiB":None if max(sizes.values())>8192 else
                time*math.prod(73728/(65536+dev.OLD[t]) for t in dev.TGT)**.25,
              "overlay":time*math.prod((65536+overlay[t])/(65536+dev.OLD[t]) for t in dev.TGT)**.25}
            print(name,totals[name])
    dump("price.json",{"start":start,"finish":stamp(),"driver":sha(Path(__file__).read_bytes()),
         "sources":pins,"files":{n:sha((HERE/n).read_bytes()) for n in ("target.json","audit.json")},
         "paired_records":sum(len(ws) for ws in old.values()),"old_bytes":dev.OLD,
         "scope":"Dev uses each actual historical word. Volume substitutes the measured natural hit fraction "
                 "per 131072-word stratum, holding old cost constant in that stratum. All outside and "
                 "misses pay front then full old same-word cost; Hard and tail neutral.",
         "summary":totals,"details":details})


if __name__=="__main__":
    main()
