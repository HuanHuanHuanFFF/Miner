"""Complete engineering counterfactual, with same-word #50 closure on every failed exp."""
from pathlib import Path
import gzip
import json
import math
from run import HERE, history, time, sha, dump, LO, HI, S


def main():
    started=time()
    old,dev,pins=history()
    doc=json.loads((HERE/"target.json").read_bytes())
    flow=(HERE/"replay.jsonl.gz").read_bytes()
    assert sha(flow)==doc["trace_sha256"]
    allrows={r[0]:r for r in map(json.loads,gzip.decompress(flow).splitlines())}
    results,summary={},{}
    for mode in ("fixed","nearby"):
        ratios=[]
        d=results[mode]={}
        sizes={}
        for t in dev.TGT:
            name=t+"_"+mode
            index=doc["columns"].index(name)
            sizes[t]=sum(doc["cases"][name]["size"].values())
            exp=old[t,"exp"]
            chosen={w:allrows[w] for w in exp}
            good=2 if mode=="fixed" else 3
            accepted=[w for w,r in chosen.items() if r[good]>1]
            central=[w for w in chosen if LO<=(w&(S-1))<HI]
            local=[(allrows[w][index],exp[w][0]) for w in accepted]
            groups=[]
            for g in range(3):
                ref=math.fsum(c*p[g] for c,p in exp.values())
                new=math.fsum((chosen[w][index]+(0 if chosen[w][good]>1 else c))*p[g]
                               for w,(c,p) in exp.items())
                groups.append({"old":ref,"new":new,
                        "accepted_mass":math.fsum(exp[w][1][g] for w in accepted)})
                ratios.append((new/ref)**(dev.W[g]/6))
            d[t]={"central":len(central),"hits":len(accepted),"groups":groups,
                "cheaper":sum(n<c for n,c in local),"avg_hit_cost":sum(a for a,b in local)/len(local),
                "avg_old_on_hits":sum(b for a,b in local)/len(local),
                "domain_mean_including_fallback":sum(chosen[w][index]+(0 if chosen[w][good]>1
                                        else exp[w][0]) for w in central)/len(central)}
        time_factor=math.prod(ratios)
        summary[mode]={"time_only":time_factor,"exp_probe_bytes":sizes,
             "overlay_bytes":{t:dev.OLD[t]+sizes[t] for t in dev.TGT},
             "overlay":time_factor*math.prod(1+sizes[t]/(65536+dev.OLD[t]) for t in dev.TGT)**.25,
             "hypothetical_8KiB":time_factor*math.prod((65536+8192)/(65536+dev.OLD[t]) for t in dev.TGT)**.25}
    data=old["rv32im","exp"]
    common=[r for w,r in allrows.items() if w in data and r[2]>1 and r[3]>1]
    delta={name:sorted(set(r[i]-r[j] for r in common))
           for name,i,j in (("rv_fixed_minus_near",5,6),("m0_fixed_minus_near",7,8),
                            ("rv_direct_minus_near",4,6))}
    print(summary)
    print(delta,len(common))
    for mode,d in results.items():
        for t,r in d.items():
            print(mode,t,r["hits"],r["cheaper"],r["avg_hit_cost"],r["avg_old_on_hits"])
    dump("price.json",{"start":started,"finish":time(),"driver_sha256":sha(Path(__file__).read_bytes()),
        "sources":pins,"target_sha256":sha((HERE/"target.json").read_bytes()),"summary":summary,
        "scope":"only paired exp dev rows change. All failures and outside add complete old same-word "
        "cost, transfer beyond marker free. Other functions, Hard and tail neutral. Direct RV only "
        "diagnostic, no mixed per-ISA C source.","common_dev_hits":len(common),"cost_deltas":delta,
        "groups":"typical,wide,uniform","base_bytes":dev.OLD,"details":results})


if __name__=="__main__":
    main()
