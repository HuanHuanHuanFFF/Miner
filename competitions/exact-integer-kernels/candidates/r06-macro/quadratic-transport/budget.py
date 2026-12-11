"""Same weights and #50 receipts as the parent. No archive/portfolio reopening."""
import json
import math

from synth import ARCH, FN, PARENT


def price(trace,target,host,parent,m,wsha):
    cubic = json.loads((PARENT/"cost.json").read_bytes())
    assert wsha == cubic["weights_sha256"]
    sizes50 = [18960,20500]
    grid = {(v[0],int(v[1],16)):v for v in trace if v[2]}
    assert set(grid)=={k for k,v in parent.items() if v[2]}
    targets = target["targets"]
    sizes = {"add_"+mode:[s+sum(targets[a][mode]["sections"].values())
                          for a,s in zip(ARCH,sizes50)] for mode in ("hot","full")}
    sizes.update({"free_outside":[8192]*2,"extend_8k":[8192]*2,"extend_gift":[8192]*2,
                  "extend_min_zero_size":[0,0]})
    lanes,paired = {},{}
    elasticity = log_eight = 0.0
    groups = (.55,.30,.05)
    for ix,arch in enumerate(ARCH):
        for name in FN:
            key = arch+"/"+name
            pts = [(w,grid[f,w],p[8+4*ix]) for (f,w),p in parent.items() if f==name and p[2]]
            assert len(pts)==6728
            weights = m.measure(m.strata([(w,y) for w,_,y in pts]),name,lambda f,s:None)
            def means(values):
                return [math.fsum(weights[:,i]*values) for i in range(3)]
            actual = {"old":means([y for _,_,y in pts])}
            assert all(abs(x-y)<3e-11 for x,y in zip(actual["old"],cubic["means"][key]["old"]))
            a,b = 5+ix*2,6+ix*2
            actual["add_hot"] = means([r[a]+(0 if r[3]==1 else y) for _,r,y in pts])
            actual["add_full"] = means([r[b]+(0 if r[3] else y) for _,r,y in pts])
            actual["free_outside"] = means([r[b] if r[3] else y for _,r,y in pts])
            used = [(r,y) for _,r,y in pts if r[3]]
            paths = targets[arch]["full"]["path_prices"]
            pr = [paths[name+":"+str(level)] for level in range(3)]
            mins = [q["min"] for q in pr]
            costs = [sum(n*p for n,p in zip(host["hot_cold"][name+s],mins[1:]))/2**22
                     for s in ("+","-")]
            center = [122<=((w>>23)&255)<131 for w,_,_ in pts]
            actual["extend_8k"] = means([costs[w>>31] if inside else y+mins[0]
                                         for inside,(w,_,y) in zip(center,pts)])
            actual["extend_gift"] = means([costs[w>>31] if inside else y
                                           for inside,(w,_,y) in zip(center,pts)])
            actual["extend_min_zero_size"] = means([mins[1] if inside else y
                                                    for inside,(_,_,y) in zip(center,pts)])
            masses = means([int(v) for v in center])
            for k,weight in enumerate(groups):
                share = weight/6 * masses[k]*mins[1]/actual["extend_min_zero_size"][k]
                elasticity += share
                # Delete all 3 multiplies, 3 adds and 2 shifts from each hot price.
                log_eight += share*math.log1p(-8/mins[1])
            lanes[key] = actual
            paired[key] = {"matched":len(used),"faster":sum(r[b]<y for r,y in used),
                           "old_mean":sum(y for _,y in used)/len(used),
                           "cubic_mean":cubic["paired"][key]["full_mean"],
                           "full_mean":sum(r[b] for r,y in used)/len(used),
                           "full_ranges":[[q["min"],q["max"]] for q in pr],
                           "min_each_path_actual_frequencies":costs,
                           "center_masses":masses}
    ratios = {}
    for scenario,ss in sizes.items():
        size = math.prod((65536+a)/(65536+b) for a,b in zip(ss,sizes50))**.25
        inst = math.prod((p[scenario][i]/p["old"][i])**(v/6)
                         for p in lanes.values() for i,v in enumerate(groups))
        ratios[scenario] = {"instructions":inst,"size":size,"combined":size*inst}
    # If every granted hot price is multiplied by alpha, each weighted
    # lane mean has ratio 1-r+r*alpha >= alpha**r (weighted AM-GM).
    gift = ratios["extend_min_zero_size"]["combined"]
    assert gift>.9 and 0<elasticity<sum(groups)
    bound = {"zero_size_hot_only":gift,"weighted_central_share":elasticity,
             "necessary_common_cut_for_0.90":1-(.90/gift)**(1/elasticity),
             "erase_eight_lower_bound":gift*math.exp(log_eight)}
    return {"weights_sha256":wsha,"paired":paired,"size_bytes":sizes,
            "ordered_groups":["typical","wide","uniform"],"proxy":ratios,"bound":bound,
            "means":lanes}
