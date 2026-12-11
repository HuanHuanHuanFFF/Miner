"""Count all lagged pairs within each same-slot arithmetic progression."""
from hashlib import sha256
import json
import gzip
from time import monotonic
from orbits import HERE, N, M, W, np, radius, source, intervals, sha, save


LENGTHS = (2,4,8,16,32,64)


def group(caps,length,slots=M):
    # Address low digits grouped by congruence modulo k. Every address
    # contributes k chains, each length r. Number of chains = N/r.
    step = N//slots//length
    assert N == step*slots*length and step>=1
    norm = N//length
    n = slots*length
    x = np.arange(1,n//2,2,dtype=np.int64)
    cnt = np.zeros(len(x),dtype=np.int64)
    for lag in range(1,length):
        d = radius(x,step*lag)
        cnt += np.minimum(N-norm*lag,caps[d])
    # h(h-1)/2 >= z*h-z(z+1)/2, for integers z and h.
    upper = np.full(len(x),N,dtype=np.int64)
    for z in range(1,length):
        upper = np.minimum(upper,(cnt+norm*z*(z+1)//2)//z)
    return upper,cnt


def fold(caps):
    end = np.arange(1,M*max(LENGTHS)//2,2,dtype=np.int64)
    hit = np.full(len(end),N,dtype=np.int64)
    by = {}
    for length in LENGTHS:
        bound,cnt = group(caps,length)
        j = end%(M*length)
        j = np.minimum(j,M*length-j)//2
        hit = np.minimum(hit,bound[j])
        by[length] = [N-int(bound.max()),N-int(bound[0]),int(cnt.max())]
    return {"by_length_miss_bound_identity_miss_max_pairs":by,
            "all_lengths_worst_inverse":int(2*hit.argmax()+1),
            "all_lengths_misses":N-int(hit.max())}


def main():
    tic = monotonic()
    src = json.loads((HERE/"orbits.json").read_bytes())
    assert src["compressed"] == sha("covers.jsonl.gz") and src["script"] == sha("orbits.py")
    raw = gzip.decompress((HERE/"covers.jsonl.gz").read_bytes())
    assert sha256(raw).hexdigest() == src["plain"]
    out = []
    for r,q in zip(source(),map(json.loads,raw.splitlines()),strict=True):
        assert r["f"]==q["f"] and r["base"]==q["base"]
        lut = np.zeros(N//2+1,dtype=np.int32)
        for (l,h),n in zip(intervals(),q["band_caps"],strict=True):
            lut[l:h+1]=n
        cuts = fold(lut)
        out.append({"f":q["f"],"base":q["base"],"single":q["misses"],**cuts,
                    "combined":max(q["misses"],cuts["all_lengths_misses"])})
    report = {"driver":sha("chains.py"),"limits":sha("orbits.json"),
              "lengths":LENGTHS,"slots":M,"representatives":M*max(LENGTHS)//4,
              "total":{k:sum(p[k] for p in out) for k in ("single","all_lengths_misses","combined")},
              "by_function":{f:sum(p["combined"] for p in out if p["f"]==f) for f in ("exp","sigmoid","tanh")},
              "rows":out,"seconds":round(monotonic()-tic,3)}
    save("chains.json",report)
    print(report["total"],report["by_function"],report["seconds"])


if __name__=="__main__":
    main()
