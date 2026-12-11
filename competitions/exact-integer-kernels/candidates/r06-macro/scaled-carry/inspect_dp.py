"""Expose the otherwise-hidden size choice and probe a one-instruction price change."""
from collections import Counter
from math import exp, log1p, log
from price import Relax, SIZES, WEIGHTS, save, sha


def plan(r,board,base,step,capped):
    # Scalar reconstruction of the active cover, independent of numpy minimum().
    slopes = r.slopes if capped else r.slopes[:-1]
    bias = r.bias[:len(slopes)]
    links = {int(i):(int(d),int(l),int(h)) for level in r.links for i,d,l,h in level.T}
    cost = []
    rates = {}
    for f in range(3):
        old,outer,mass = r.lanes[3*board+f]
        for d in range(1,9):
            c = base+step*(d-1)
            rates[f,d] = [w*log((o+m*c)/b)/(6*m) for w,o,m,b in zip(WEIGHTS,outer,mass,old)]
    for i,(f,*weights) in enumerate(r.mass):
        d = links[i][0] if i in links else 1
        cost.append((sum(w*t for w,t in zip(weights,rates[f,d])) if d<=8 else float("inf"), 8+4*d))
    vals = []
    for line,(a,b) in enumerate(zip(slopes,bias)):
        best = [v+float(a)*c for v,c in cost]
        split = set()
        for i,(d,l,h) in links.items():
            if best[l]+best[h] < best[i]:
                best[i] = best[l]+best[h]
                split.add(i)
        x = sum(best[i] for i in r.roots)+float(b)-log1p(SIZES[board]/65536)/4
        vals.append((x,line,split))
    x,line,split = min(vals,key=lambda v:v[0])
    hist = Counter()
    todo = r.roots.copy()
    while todo:
        i = todo.pop()
        if i in split:
            todo.extend(links[i][1:])
        else:
            hist[(cost[i][1]-8)//4] += 1
    return {"board":board,"price":[base,step],"cap_gift":capped,"log_term":x,"line":line,
            "bytes":sum((8+4*d)*n for d,n in hist.items()),"leaves_by_depth":dict(sorted(hist.items()))}


def run():
    r = Relax()
    a = plan(r,0,18,3,False)
    arch = [plan(r,1,24,7,False),plan(r,1,24,7,True),plan(r,1,23,7,False)]
    vals = [exp(a["log_term"]+b["log_term"]) for b in arch]
    assert abs(vals[0]-.9038217590996456) < 1e-10 and abs(vals[1]-.8846126106759018) < 1e-10
    doc = {"driver":sha("inspect_dp.py"),"sources":{n:sha(n) for n in
           ("price.py","price.json","constrained.py","constrained.json")},
           "rv":a,"arm":arch,"lower_proxies":vals}
    save("inspect.json",doc)
    print(vals,[v["bytes"] for v in [a]+arch])


if __name__ == "__main__":
    run()
