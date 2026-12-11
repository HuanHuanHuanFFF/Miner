"""Minimize a concave lower estimator over every tree, not the smallest table only."""
from functools import lru_cache
import gzip
import json
import math
import sys
from time import monotonic

import numpy as np

from grid import HERE, N, dig, sha, save

SIZES = (18960,20500)
WEIGHTS = (.55,.30,.05)


def modules():
    pins = {"central-budget/screen.py":"aa275c653fbbf93dbae82e57238cb63612eecc4dd77358756fb59b6e1543260a",
            "remainder-jet/check.py":"180520dfbf7e37d39ce36eb2699534d3d9cfc7beb319f0a623d395579d1b5b29",
            "remainder-jet/design.py":"7887758bf6ca0b8acf6312eecb466c0b17d75dbf6036d87ae7a8a7677ebc5972"}
    assert all(sha(HERE.parent/p) == h for p,h in pins.items())
    sys.path[:0] = [str(HERE.parent/n) for n in ("central-budget","remainder-jet")]
    import screen
    import check
    return screen,check,pins


def source():
    doc = json.loads((HERE/"tree.json").read_bytes())
    assert doc["driver"] == sha("tree.py") and doc["grid"] == sha("grid.json")
    raw = gzip.decompress((HERE/"cells.jsonl.gz").read_bytes())
    assert doc["raw"] == dig(raw)
    return {tuple(row[:4]):row[4] for row in map(json.loads,raw.splitlines())}


def paired():
    h,u,pins = modules()
    history,meta = u.dev()
    lanes = []
    for a in u.ARCH:
        for f in u.FN:
            xs = h.strata([(w,c) for w,(_,c) in history[a,f].items()])
            base = np.array([x[2] for x in xs],dtype=float)
            all_ = h.measure(xs,f,lambda f,s: None)
            inside = h.measure(xs,f,lambda f,s: (1/32,16.))
            old = base@all_
            assert max(abs(old-meta["targets"][a]["lanes"][f]["per_source"]["50"][:3])) < 4e-11
            lanes.append([old.tolist(),(base@(all_-inside)).tolist(),inside.sum(axis=0).tolist()])
    return h,u,pins,lanes,meta["raw_sha256"]


class Relax:
    def __init__(self,limit=65536):
        self.h,self.u,self.pins,self.lanes,self.dev = paired()
        self.minimum = source()
        self.limit = limit
        self.by_depth = [[] for _ in range(14)]
        self.roots = []
        self.mass = []
        def add(g,e,l,n):
            key = (g,e,l,n)
            d = self.minimum.get(key,1)
            i = len(self.mass)
            a = math.ldexp(1+l/N,e)
            b = math.ldexp(1+(l+n)/N,e)
            typ = sum(self.h.density(self.u.FN[g//2],s,a,b)
                      for s in ((0,1) if g==4 else (g&1,)))
            z = n/N*(2 if g == 4 else 1)
            self.mass.append((g//2,typ,z/78,z/512))
            if d>1:
                left = add(g,e,l,n//2)
                right = add(g,e,l+n//2,n//2)
                self.by_depth[n.bit_length()-1-10].append((i,d,left,right))
            return i
        for g in range(5):
            for e in range(-5,4):
                self.roots.append(add(g,e,0,N))
        self.fn = np.array([k[0] for k in self.mass])
        self.mu = np.array([k[1:] for k in self.mass])
        self.links = [np.array(v,dtype=np.int32).T for v in self.by_depth if v]
        for f in range(3):
            roots = [i for i in self.roots if self.fn[i]==f]
            assert max(abs(self.mu[roots].sum(axis=0)-self.lanes[f][2]))<5e-12
        # Chords are minorants on the covered interval. For any larger table
        # charge only the last breakpoint using an additional horizontal line.
        knots = np.arange(0,limit+1,2048)
        values = np.log1p(knots/65536)/4
        self.slopes = np.append(np.diff(values)/np.diff(knots),0.)
        self.bias = values-self.slopes*knots

    @lru_cache(maxsize=512)
    def lower(self,ia,enter,per):
        # Log of each group mean, conditional Jensen over only the new domain.
        # At depth d the assigned price is enter + (d-1)*per, all positive.
        rates = np.zeros((3,9,3))
        const = -math.log1p(SIZES[ia]/65536)/4
        for f in range(3):
            b,o,mass = map(np.asarray,self.lanes[3*ia+f])
            const -= np.dot(np.log(b),WEIGHTS)/6
            for d in range(1,9):
                rates[f,d-1] = np.log(o+mass*(enter+(d-1)*per))*WEIGHTS/(6*mass)
            rates[f,8] = 1e50
        v = (self.mu*rates[self.fn,0]).sum(axis=1)[:,None]+12*self.slopes
        for ids,ds,left,right in self.links:
            # Leaves with 9 as their minimum order cannot be closed here.
            leaf = (self.mu[ids]*rates[self.fn[ids],ds-1]).sum(axis=1)
            byte = 8.+4.*ds
            v[ids] = np.minimum(v[left]+v[right],leaf[:,None]+byte[:,None]*self.slopes)
        return float(np.exp(np.min(self.bias+v[self.roots].sum(axis=0))+const))

    def ratio(self,rv,arm):
        return self.lower(0,*rv)*self.lower(1,*arm)


def run():
    tic = monotonic()
    r = Relax()
    prices = [((18,3),(18,3)), ((18,3),(24,7)), ((18,3),(28,10)),
              ((18,3),(30,14)), ((20,3),(30,14)), ((20,3),(35,18))]
    scenarios = [[rv,arm,r.ratio(rv,arm)] for rv,arm in prices]
    frontier = []
    for extra in (3,7,10,14,18):
        lo,hi = 1.,60.
        for _ in range(17):
            mid = (lo+hi)/2
            if r.ratio((18,3),(mid,extra)) > .90:
                hi = mid
            else:
                lo = mid
        frontier.append({"M0_per_extra_stage":extra,"M0_base_boundary":(lo,hi),
                         "ratios_at_bounds":[r.ratio((18,3),(v,extra)) for v in (lo,hi)]})
    return {"driver":sha("price.py"),"tree":sha("tree.json"),"sources":r.pins,"dev":r.dev,
            "domain":"uniform central price by depth, outside old, Hard/tail ratio 1",
            "table_chords_step":2048,"size_capped_at":r.limit,"nodes":len(r.mass),
            "means_old_outside_contribution_mass":r.lanes,
            "rv_and_m0_base_and_per_extra_then_lower_proxy":scenarios,
            "threshold_fixed_RV18_plus3":frontier,"seconds":round(monotonic()-tic,3)}


if __name__ == "__main__":
    out = run()
    save("price.json",out)
    print(out["rv_and_m0_base_and_per_extra_then_lower_proxy"])
    print([x["M0_base_boundary"] for x in out["threshold_fixed_RV18_plus3"]])
