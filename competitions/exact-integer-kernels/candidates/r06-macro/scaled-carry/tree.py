"""Certified obstructions on a sparse grid of true output ranks. No fitting verdict."""
from collections import Counter
from functools import lru_cache
import gzip
import json
import math
from pathlib import Path
import time

import numpy as np

from grid import HERE, K, N, Q, dig, points, read_grid, save, sha, stride


@lru_cache(maxsize=20)
def nodes(n):
    # t, x centered and scaled to [-1,1], interpolation basis.
    t = np.array([a+b-n//2 for a in range(0,n,K) for b in (0,K-1)],dtype=np.int64)
    x = (t.astype(float)*2+1)/(n-1)
    return t,x,np.polynomial.chebyshev.chebvander(x,8)


def exact(t,y,bounds,ids):
    u = [int(t[i]) for i in ids]
    denom = [math.prod(v-r for r in u if r!=v) for v in u]
    l = math.lcm(*denom)
    w = [l//v for v in denom]
    dist = 2*Q*abs(sum(ww*int(y[i]) for ww,i in zip(w,ids)))
    limit = sum(abs(ww)*int(bounds[i]) for ww,i in zip(w,ids))
    return u if dist > limit else None


def cut(n,y,rad,d):
    # Float arithmetic only selects witnesses; the return gate is all-integer.
    t,x,basis = nodes(n)
    if len(y) < d+2:
        return None
    k = d+2
    ids = np.array([i*(len(y)-1)//(d+1) for i in range(k)])
    w = rad.astype(float)/(2*Q)
    v = (y-y[0]).astype(float)
    mat = np.empty((k,k))
    signs = 1-2*(np.arange(k)%2)
    p = basis[:,:d+1]
    for _ in range(14):
        mat[:,:-1] = p[ids]
        mat[:,-1] = signs*w[ids]
        try:
            h = np.linalg.solve(mat,v[ids])
        except np.linalg.LinAlgError:
            return None
        if abs(h[-1]) > .9999999:
            witness = exact(t,y,rad,ids)
            if witness:
                return witness
        err = (v - np.einsum("ij,j->i",p,h[:-1]))/w
        j = int(np.argmax(np.abs(err)))
        if abs(err[j]) <= 1.000000001 or j in ids:
            break
        at = int(np.searchsorted(ids,j))
        same = (err[j] >= 0) == (signs[min(at,k-1)]*h[-1] >= 0)
        if at == k:
            if same:
                ids[-1] = j
            else:
                ids[:-1] = ids[1:]
                ids[-1] = j
        elif same:
            ids[at] = j
        elif at:
            ids[at-1] = j
        else:
            ids[1:] = ids[:-1]
            ids[0] = j
    return None


def minimum(g,e,n,ranks):
    b = int(min(ranks[0],ranks[-1])) >> 23
    top = int(max(ranks[0],ranks[-1])) >> 23
    if top-b > 1:
        return 9,[]
    if n <= K or ranks[0] == ranks[-1]:
        return 1,[]
    a = (ranks >> 23)-b
    assert 0 <= a.min() <= a.max() <= 1
    y = ((ranks & 0x7fffff) | 0x800000) << a
    rad = (Q << a)+(np.abs(nodes(n)[0]) << (2+stride(g,e)))
    last = []
    for d in range(1,9):
        witness = cut(n,y,rad,d)
        if not witness:
            return d,last
        last = witness
    return 9,last


def walk(g,e,start,n,ys,cuts):
    d,why = minimum(g,e,n,ys)
    if d == 1:
        return 12
    cuts.append([g,e,start,n,d,why])
    cost = 8+4*d if d <= 8 else 1<<30
    j = len(ys)//2
    a = walk(g,e,start,n//2,ys[:j],cuts)
    b = walk(g,e,start+n//2,n//2,ys[j:],cuts)
    return min(cost,a+b)


def main():
    tic = time.monotonic()
    cells = []
    costs = {}
    for (g,e),ys in read_grid().items():
        costs[f"{g}:{e}"] = walk(g,e,0,N,np.asarray(ys,dtype=np.int64),cells)
    raw = "".join(json.dumps(row,separators=(",",":"))+"\n" for row in cells).encode()
    (HERE/"cells.jsonl.gz").write_bytes(gzip.compress(raw,mtime=0))
    doc = {"driver":sha("tree.py"),"grid":sha("grid.json"),"numpy":np.__version__,
           "compressed":sha("cells.jsonl.gz"),"raw":dig(raw),"nodes":len(cells),
           "proofs_by_min_degree_9_forbidden":dict(Counter(v[4] for v in cells)),
           "output_width_forbidden":sum(not v[5] for v in cells),
           "literal_byte_bound":sum(costs.values()),"root_bounds":costs,
           "seconds":round(time.monotonic()-tic,3)}
    save("tree.json",doc)
    print({k:v for k,v in doc.items() if k not in ("driver","grid","compressed","raw","root_bounds")})


if __name__ == "__main__":
    main()
