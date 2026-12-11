"""Reconstruct conditional paired-price screens, with independent per-bin gains."""
import sys
import json
import math
from orbits import HERE,N,PARENT,sha,save,source


def run():
    source()
    sys.path.insert(0,str(PARENT))
    import price as p
    assert p.N==N and sha(p.__file__) == "644e9a14d04ca06b351cd45a82e5144967685cc92394005220924cb95e68e972"
    d = json.loads((HERE/"chains.json").read_bytes())
    lanes,pins = p.history()
    sizes = {"private_scale_records_only":4096,"share_output_header_only":2048}
    metrics = {}
    for cap in ("ignore","single","combined"):
        for fee,miss in ((8,"free"),(8,"tag"),(8,"post"),(10,"post")):
            seq = {}
            for (a,f),rows in lanes.items():
                limits = {int(x["base"],16):N-(0 if cap=="ignore" else x[cap])
                          for x in d["rows"] if x["f"]==f}
                seq[a+"/"+f] = [p.tally(rows,f,g,limits,fee,miss) for g in range(3)]
            speed = math.prod((new/old)**(power/6) for v in seq.values()
                              for (old,new,mass),power in zip(v,p.POWERS))
            ratios = {}
            for k,b in sizes.items():
                for add_old in (False,True):
                    sf = math.prod((65536+t+b+old*add_old)/(65536+old)
                                   for t,old in zip(p.FRONT,p.OLD))**.25
                    ratios[k+("_plus_old" if add_old else "")]=sf*speed
            metrics[f"{cap}/{fee}/{miss}"] = {"ratio":ratios,"groups":seq}
    return {"driver":sha("prices.py"),"parent":sha("chains.json"),"pins":pins,
            "front_sizes":p.FRONT,"old_sizes":p.OLD,"appended_bytes":sizes,
            "group_fields":"base, conditional, minimum deferred mass; typical/wide/uniform",
            "cases":metrics}


if __name__=="__main__":
    result = run()
    save("prices.json",result)
    for k,v in result["cases"].items():
        print(k,*[round(t,7) for t in v["ratio"].values()])
