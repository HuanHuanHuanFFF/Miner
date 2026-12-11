"""Separate image density from error width: exact phase-margin on fixed dev only."""
from collections import Counter
from fractions import Fraction as F
import gzip
import json
from time import perf_counter

from audit import H as decH, dy, e as de, project, rounded_cell
from interval import HERE, Q, Walk, digest, dump, exp, hx, output, parts, plus1, stamp
from lattice import reduced, seed_v


def frac(w):
    m,p = parts(w)
    return F(m,1<<p)


def dmids(a,b,c,f):
    lo,hi = (a+b)/2,(b+c)/2
    return (lo,hi) if f=="D" else (1-hi,1-lo) if f=="S" else ((1-hi)/2,(1-lo)/2)


def phase_safe(H,dlo,dhi,p):
    a,b = exp(1,p+1)
    if dlo < F(Q*Q,H[1]*b) and F(b,H[0]) < dhi:
        return True
    # Prove that the symmetric half-tick radius actually crosses a midpoint.
    assert F(Q*Q,H[0]*a) < dlo or F(a,H[1]) > dhi
    return False


def bound(H,dlo,dhi):
    l,r = 0,72
    assert not phase_safe(H,dlo,dhi,l) and phase_safe(H,dlo,dhi,r)
    while r-l>1:
        m = (l+r)//2
        if phase_safe(H,dlo,dhi,m):
            r=m
        else:
            l=m
    return r


def main():
    st = stamp()
    start = perf_counter()
    g = (HERE/"central-dev.jsonl.gz").read_bytes()
    rt = json.loads((HERE/"phase.json").read_bytes())
    assert digest(g)==rt["trace_binding"]["central-dev.jsonl.gz"]["gzip_sha256"]
    c = {f:Counter() for f in ("D","S","T")}
    first_q32, toughest = {},{}
    stats = {f:Counter() for f in c}
    wlk = Walk()
    for line in gzip.decompress(g).splitlines():
        row = json.loads(line)
        f = row["chart"]
        x,y = (int(row[k],16) for k in ("common_z","exact"))
        H = plus1(exp(*parts(x)))
        assert output(f,H)==y
        d,dhi = dmids(*(frac(w) for w in (y-1,y,y+1)),f)
        p = bound(H,d,dhi)
        c[f][p]+=1
        l,r = decH(dy(x))
        rounded_cell(y,*project(f,l,r))
        for p0,k in ((p,True),(p-1,False)):
            a,b = de(F(1,1<<(p0+1)))
            if k:
                assert d < 1/(r*b) and b/l < dhi
            else:
                assert 1/(l*a) < d or a/r > dhi
        (n,k,q),v = reduced(H,seed_v(x),32,wlk,f,y)
        assert q==32 and not v["gap"]
        stats[f]["words"]+=1
        stats[f]["exact_nearest_reduced_Q32_wrong"]+=v["nearest_wrong"]
        base = {k0:row[k0] for k0 in ("raw_input","common_z","exact")}
        if not f in toughest or p>toughest[f]["symmetric_half_tick_min_p"]:
            toughest[f] = {**base,"symmetric_half_tick_min_p":p}
        if v["nearest_wrong"] and f not in first_q32:
            # Verify that the given two adjacent points, including possible n seam,
            # have the claimed outputs/nearest index using the independent exp source.
            a = tuple((1<<n)*g0 for g0 in de(F(k,1<<32)))
            b = tuple((1<<n)*g0 for g0 in de(F(k+1,1<<32)))
            if b[0]>1<<(n+1):
                b = (F(1<<(n+1)),)*2
            assert a[1]<l<=r<b[0]
            assert (l*l>a[1]*b[1]) if v["nearest_index"] else (r*r<a[0]*b[0])
            for j,s in zip(v["outputs_at_two_inputs"],(a,b)):
                rounded_cell(int(j,16),*project(f,*s))
            first_q32[f] = {**base,"left_phase_n_k_p":[n,k,q],**v}
    assert sum(v["words"] for v in stats.values())==2048
    assert {f:max(v) for f,v in c.items()}=={f:v["symmetric_half_tick_min_p"] for f,v in toughest.items()}
    o = {"start":st,"end":stamp(),"seconds":perf_counter()-start,
         "sources":{n:digest((HERE/n).read_bytes()) for n in
             ("interval.py","lattice.py","audit.py","margin.py")},
         "phase_receipt_sha256":digest((HERE/"phase.json").read_bytes()),
         "central_dev_trace_sha256":digest(g),"precision_histogram_by_projection":c,
         "tightest_finite_symmetric_phase_margins":toughest,
         "exact_phase_Q32_nearest_wrong_counts":stats,"first_exact_Q32_nearest_wrong":first_q32,
         "scope":"p is minimal for all signed phase errors <=2^(-p-1) about true v to keep this word. "
                 "Not minimum for a particular offset of a lattice or full-domain sufficiency. "
                 "Every p and p-1 checked by two exp kernels. Q32 nearest tested separately."}
    dump("margin.json",o)
    print(toughest,stats,first_q32)


if __name__=="__main__":
    main()
