"""Independent integer replay of rank inequalities and identification of seam failures."""
from collections import Counter
from fractions import Fraction as F
from math import prod
import gzip
import json
import struct

from grid import HERE, N, K, Q, helper, dig, jobs, read_grid, save, sha, stride


def idx(t):
    k,j = divmod(t,K)
    assert j == 0 or j == K-1
    return 2*k+int(j>0)


def integer_cuts(data):
    doc = json.loads((HERE/"tree.json").read_bytes())
    assert sha("tree.py") == doc["driver"] and sha("grid.json") == doc["grid"]
    raw = gzip.decompress((HERE/"cells.jsonl.gz").read_bytes())
    assert dig(raw) == doc["raw"] and sha("cells.jsonl.gz") == doc["compressed"]
    bounds = {}
    min_gap = None
    for g,e,start,n,d,ts in map(json.loads,raw.splitlines()):
        key = g,e,start,n
        assert n&(n-1) == 0 and start%n == 0 and 2*K <= n <= N and 0 <= start <= N-n
        assert key not in bounds and 2 <= d <= 9
        ranks = data[g,e]
        l,h = sorted(x>>23 for x in (ranks[idx(start)],ranks[idx(start+n-1)]))
        if ts:
            assert h-l <= 1 and len(ts) == len(set(ts)) == d+1
            # Unscaled output units, lower normal ULP in this cell is one.
            ws = [F(1,prod(x-v for v in ts if v!=x)) for x in ts]
            assert all(sum(a*x**i for x,a in zip(ts,ws)) == 0 for i in range(d))
            delta = radius = 0
            for t,a in zip(ts,ws):
                assert -n//2 <= t < n//2
                y = ranks[idx(start+n//2+t)]
                k = (y >> 23)-l
                assert 0 <= k <= 1
                delta += a*(((y&0x7fffff)+0x800000)<<k)
                radius += abs(a)*(F(1<<k,2)+F(2*abs(t)*(1<<stride(g,e)),Q))
            gap = abs(delta)-radius
            assert gap > 0
            relative = gap/sum(map(abs,ws))
            if min_gap is None or relative < min_gap:
                min_gap = relative
        else:
            assert h-l > 1 and d == 9
        bounds[key] = d
    size = {}
    for (g,e,start,n),d in sorted(bounds.items(),key=lambda item:item[0][3]):
        child = sum(size.get((g,e,l,n//2),12) for l in (start,start+n//2))
        size[g,e,start,n] = min(8+4*d,child) if d<=8 else child
    roots = {f"{g}:{e}":size.get((g,e,0,N),12) for g,e,_ in jobs()}
    assert roots == doc["root_bounds"] and sum(roots.values()) == doc["literal_byte_bound"]
    assert len(bounds) == doc["nodes"]
    return {"verified":len(bounds),"min_positive_gap_in_lower_ULPs":str(min_gap),
            "byte_bound":sum(roots.values())}


def seam_check(data):
    doc = json.loads((HERE/"seams.json").read_bytes())
    raw = gzip.decompress((HERE/"seams.u32le.gz").read_bytes())
    assert dig(raw) == doc["truth_degree1_degree4"]
    rows = [(g,e,w+j*4096) for g,e,w in jobs() for j in range(N//4096)
            if data[g,e][8*j]>>23 != data[g,e][8*j+7]>>23]
    assert [(c["g"],c["e"],c["start"]) for c in doc["cells"]] == rows
    errors = []
    cnt = Counter()
    engine = helper("astra-front/audit.py")
    for j,(truth,first,full) in enumerate(struct.iter_unpack("<III",raw)):
        i,k = divmod(j,4096)
        g,e,w = rows[i]
        w += k
        c = doc["cells"][i]
        c1,c2,c3,c4,cut,r,H0,L0,H1,L1 = c["row"]
        t,a = k-2048,(truth >> 23)-127-c["b"]
        assert a in (0,1) and a == (int(w>=cut) ^ (w>>31))
        cnt[a] += 1
        slope = c1+((c2+((c3+(c4*t//4096))*t//4096))*t//4096)
        for actual,v in ((full,slope),(first,c1)):
            p = c["D"]+(t<<r)*v
            got = ((126+c["b"]+a)<<23)+((p+(Q//2<<a))>>(32+a))
            assert got == actual
        if full == truth:
            continue
        engine.verify(("exp","sigmoid","tanh")[g//2],w,truth)
        want = (truth%0x800000+0x800000)<<a
        mid = (want*Q)+((1 if full>truth else -1)*(Q//2<<a))
        precise = F(t,4096)
        undropped = c1+precise*(c2+precise*(c3+precise*c4))
        true_x = F(0x800000|(w&0x7fffff),1<<(23-e))
        assert g == 3
        lo,hi = engine.bounds(w & 0x7fffffff)
        l,h = [F(engine.ONE,engine.ONE+x)*(Q<<(23-c["b"]))-mid for x in (hi,lo)]
        dropped = c["D"]+(t<<r)*slope-mid
        smooth = c["D"]+(t<<r)*undropped-mid
        assert l*h>0 and l*dropped <= 0
        errors.append({"raw":f"{w:08x}","exact":f"{truth:08x}","actual":f"{full:08x}",
                       "magnitude":str(true_x),"index":i,"a":a,"cut":f"{cut:08x}",
                       "units":"lower-binade ULP / 2^32, relative to the contested midpoint",
                       "distance":dropped,"without_intermediate_floors":str(smooth),
                       "true_interval":[str(l),str(h)]})
    assert sum(cnt.values()) == doc["words"] and len(errors) == doc["count_wrong_depth_1_and_4"][1]
    return {"rows":len(rows),"lower_upper":dict(cnt),"errors":errors}


def run():
    grid = read_grid(True)
    return {"driver":sha("audit.py"),"receipts":{n:sha(n+".json") for n in ("grid","tree","seams")},
            "cuts":integer_cuts(grid),"seam":seam_check(grid)}


if __name__ == "__main__":
    report = run()
    save("audit.json",report)
    print(report["cuts"])
    for v in report["seam"]["errors"]:
        print(v["raw"],v["distance"],float(F(v["without_intermediate_floors"])),float(F(v["true_interval"][0])))
