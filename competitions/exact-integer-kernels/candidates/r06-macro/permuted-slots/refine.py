"""Unequal chains, with paired lifts for non-invertible address multipliers."""
import gzip
import json
import sys
from math import prod
from time import monotonic

from orbits import HERE, PARENT, N, M, W, U, data, save, sha, source, np

STEP = 256


def nonwrap(parts,ln,d):
    total = 0
    # Traverse the common refinement of the two ordered partitions.
    i = j = 0
    while j<len(parts) and i<len(parts):
        a,b,k,curve,rate,r,s = parts[i]
        c,e,q,_,rate2,*_ = parts[j]
        n = min(b,e-d)-max(a,c-d)+1
        if n>0:
            if i==j:
                gap = curve*d
            else:
                z = (k-q)*ln
                lower = z+min(0,k-q)+d*r
                upper = z+max(0,k-q)+d*s
                rho = max(0,lower,-upper)
                gap = max(rate*rho//(U+rho),max(0,rate*lower,-rate2*upper)//U)
            total += min(n, M*(2+3*U//gap)) if gap else n
        i += int(b<=e-d)
        j += int(b>=e-d)
    assert total<=N-d
    return total


def pointwise(row):
    p,ln = data(row)
    caps = [N]
    for d in range(STEP,N//2+1,STEP):
        parts = nonwrap(p,ln,d)+nonwrap(p,ln,N-d)
        omit = sum(min(b-a+1,d+M*(2+3*U//(k*d))) for a,b,_,k,*_ in p)
        caps.append(min(parts,omit))
    return np.asarray(caps,dtype=np.int64)


def solve(pairs,groups):
    # Find the greatest H not exceeding N for which balancing H points over
    # groups takes at most this many pairs. Integer support at the active level.
    z = ((1+np.sqrt(1+8*pairs/groups))*.5).astype(np.int64)
    assert np.all(z>=1)
    assert np.all(z*(z-1)*groups<=2*pairs) and np.all(z*(z+1)*groups>2*pairs)
    return np.minimum(N,(pairs+groups*z*(z+1)//2)//z)


def lift(caps,copies):
    assert copies in (1,2)
    period,span = N//copies//STEP,W//copies//STEP
    x = np.arange(1,period//2,2,dtype=np.int64)
    table = np.arange(1,span)[:,None]*x[None,:]%period
    if copies==1:
        # Oriented pairs at one residue gap; cap is symmetric in d,N-d.
        cost = caps[np.minimum(table,period-table)]
    hit = np.full(len(x),N,dtype=np.int64)
    best = np.zeros(len(x),dtype=np.uint16)
    for q in range(1,span):
        groups = M*q*STEP
        if copies==1:
            avail = N - M*STEP*np.arange(q,span,q)
            count = np.minimum(cost[q-1::q],avail[:,None]).sum(axis=0)
        else:
            # Two preimages of every reduced residue. For a pair of distinct
            # residues their four unordered pairs have two circular distances.
            z = table[q-1::q]
            avail = (N-2*M*STEP*np.arange(q,span,q))[:,None]
            count = (np.minimum(caps[z],avail)+np.minimum(caps[period-z],avail)).sum(axis=0)
            count += caps[period]//2
        bound = solve(count,groups)
        best[bound<hit] = q
        hit = np.minimum(hit,bound)
    j = int(hit.argmax())
    return {"miss":N-int(hit[j]), "representative":int(x[j]),
            "active_q":int(best[j]),"representatives":len(x)}


def run():
    began = monotonic()
    rows = []
    caps = []
    backup = json.loads((HERE/"even.json").read_bytes())
    for src,r in zip(source(),backup["rows"],strict=True):
        assert src["base"]==r["base"] and src["f"]==r["f"]
        b = pointwise(src)
        caps.append(b.astype("<u4").tobytes())
        odd = lift(b,1)
        even = lift(b,2)
        quarter,half = map(int,(b[N//4//STEP],b[N//2//STEP]))
        # For A divisible by 4, four points in each quarter orbit, and
        # the unordered diameters count once per two oriented pairs.
        groups = N//4
        quad = N-int(solve(np.asarray([quarter+half//2]),groups)[0])
        a = max(odd["miss"],r["odd"])
        u = max(r["twice_odd"],even["miss"])
        v = max(r["divisible_by_four"],quad)
        rows.append({"f":r["f"],"base":r["base"],"odd_certificate":odd,
                     "twice_odd_certificate":even,"mult_four_certificate":quad,
                     "odd":a,"even":min(u,v),"any":min(a,u,v)})
    raw = b"".join(caps)
    (HERE/"precise.u32le.gz").write_bytes(gzip.compress(raw,mtime=0))
    sys.path.insert(0,str(PARENT))
    import price as p
    archive,_ = p.history()
    summary = {}
    for kind in ("odd","even","any"):
        total = {f:sum(r[kind] for r in rows if r["f"]==f) for f in ("exp","sigmoid","tanh")}
        results = {}
        for miss in ("free","tag","post"):
            vec = {a+"/"+f:[p.tally(q,f,j,{int(r["base"],16):N-r[kind] for r in rows if r["f"]==f},
                                     8,miss) for j in range(3)] for (a,f),q in archive.items()}
            instr = prod((y/x)**(weight/6) for vv in vec.values()
                         for (x,y,_),weight in zip(vv,p.POWERS))
            results[miss] = {"groups":vec,"private_shared":[instr*prod((65536+s+b)/(65536+t)
                for s,t in zip(p.FRONT,p.OLD))**.25 for b in (4096,2048)]}
        summary[kind] = {"by_fn":total,"total":sum(total.values()),"price":results}
    return {"driver":sha("refine.py"),"prior":sha("even.json"),"limits":sha("precise.u32le.gz"),
            "step":STEP,"entries":len(raw)//4,"summary":summary,"rows":rows,
            "seconds":round(monotonic()-began,3)}


if __name__=="__main__":
    doc = run()
    save("refine.json",doc)
    for name,d in doc["summary"].items():
        print(name,d["total"],d["by_fn"],[v["private_shared"] for v in d["price"].values()])
    print(doc["seconds"])
