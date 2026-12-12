"""All four input binades, exact dev words and weighted natural action populations."""
import gzip
import json
import math
from pathlib import Path
import struct
from build import HERE,FN,M,LO,D,stamp,sha,dump,host


def evaluate(path,report):
    old,dev,pins=host.history()
    meta=json.loads((path/"host.json").read_bytes())
    doc=json.loads((path/"target.json").read_bytes())
    flow=(path/"target.u32le.gz").read_bytes()
    assert sha(flow)==doc["trace"]
    data={(FN[f],w):r for f,w,*r in struct.iter_unpack("<6I",gzip.decompress(flow))}
    summaries={}
    details={}
    for mode in ("dev","volume"):
        time=free=1.
        sizes={}
        for ti,t in enumerate(dev.TGT):
            charges=doc["cases"][t]
            sizes[t]=sum(charges["sizes"].values())
            for fi,f in enumerate(FN):
                ws=old[t,f]
                lanes={}
                new={}
                inside={}
                def fee(tag):
                    hist=charges["costs"][f+tag]
                    return max(map(int,hist))
                hit=fee("hit")
                miss=fee("miss")
                for w,(c,p) in ws.items():
                    _,a,rv,mo=data[f,w]
                    actual=(rv,mo)[ti]
                    inside[w]=bool(a)
                    if not a:
                        new[w]=c+actual
                        continue
                    j=(w-LO[fi])>>17
                    assert actual<=(hit if a>1 else miss) and 0<=j<256
                    k=j>>6
                    weight=(meta["hits_per_stratum"][f][j]/(1<<17) if mode=="volume" else int(a>1))
                    new[w]=(weight*hit+(1-weight)*(miss+c) if mode=="volume" else actual+(0 if a>1 else c))
                    counts=lanes.setdefault(k,{"e":w//M-383,"N":0,"accept":0.,"old":0.,"new":0.})
                    counts["N"]+=1
                    counts["accept"]+=weight
                    counts["old"]+=c
                    counts["new"]+=new[w]
                assert len(lanes)==4 and all(r["N"]==64 for r in lanes.values())
                scores=[]
                for i,weight in enumerate(dev.W):
                    ref=math.fsum(c*p[i] for w,(c,p) in ws.items())
                    full=math.fsum(new[w]*p[i] for w,(c,p) in ws.items())
                    solo=math.fsum((new[w] if inside[w] else c)*p[i] for w,(c,p) in ws.items())
                    time*=(full/ref)**(weight/6)
                    free*=(solo/ref)**(weight/6)
                    scores.append([ref,full,solo])
                avg=[sum(r[z] for r in lanes.values())/256 for z in ("old","new")]
                details[mode+"/"+t+"/"+f]={"means":avg,"bins":lanes,"hit_miss":[hit,miss],
                       "scores":scores}
                print(mode,t,f,[round(x,4) for x in avg],
                      [round((r["new"]-r["old"])/64,3) for r in lanes.values()])
        overlay={t:dev.OLD[t]+sizes[t] for t in dev.TGT}
        summaries[mode]={"size":sizes,"overlay_size":overlay,"time":time,
                "gift_size_outside":free,"overlay":time*math.prod(
                       (65536+overlay[t])/(65536+dev.OLD[t]) for t in dev.TGT)**.25}
        print(mode,summaries[mode])
    dump(report,{"start":stamp(),"driver":sha(Path(__file__).read_bytes()),"sources":pins,
         "inputs":{n:sha((path/n).read_bytes()) for n in ("target.json","host.json")},
         "scope":"Dev: frozen historical representative. Volume: measured full hit rate per natural "
         "131072-word stratum with the same old stratum cost; use largest observed probe cost per "
         "in-domain action when its cost varies. All misses and out-of-domain pay "
                 "entire old same-word call plus front to marker. Hard and tail held equal.",
         "target_pairs":sum(len(ws) for ws in old.values()),"old_size":dev.OLD,
         "summary":summaries,"detail":details})


if __name__=="__main__":
    evaluate(HERE,"price.json")
