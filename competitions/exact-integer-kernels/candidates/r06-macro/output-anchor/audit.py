"""Replay the ideal-prefix contract and midpoint witnesses using rational series."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
import gzip
import json
import re

from common import HERE,t,SHA,hx,Q,B,LN,E,STEP,PLO,PHI,LO,HI,SIGN,raw,key,pinned
from synth import load,value,pref


@cache
def log_series(y):
    # Independent from generator Decimal.ln: log(y)=2 atanh((y-1)/(y+1)).
    assert 1<=y<=2
    z = (y-1)/(y+1)
    u = z
    dc = z*z
    ne = 38
    v = F(0)
    for i in range(ne):
        v += 2*u/(2*i+1)
        u *= dc
    return v, v+2*u/((2*ne+1)*(1-dc))


def log_any(y):
    e = y.numerator.bit_length()-y.denominator.bit_length()
    e -= y<F(2)**e
    a,b = sorted(e*v for v in log_series(F(2)))
    c,d = log_series(y/F(2)**e)
    return a+c,b+d


def audit_prefixes(cuts):
    l2,h2 = log_series(F(2))
    assert round(Q*l2)==round(Q*h2)==LN
    assert 12*max(abs(LN-Q*l2),abs(LN-Q*h2))+F(1,2)<2
    dmax = F(1,B)+F(4,Q)
    assert 63*dmax+1+Q*dmax**3/(6*(1-dmax))<2
    assert (2+4/(1-dmax))*(2*B-1)<E
    tab = [int(v) for v in re.findall(r"\b([0-9]+)u",(HERE/"log-table.c").read_text(encoding="ascii"))]
    ref = [log_series(F(B+j,B)) for j in range(B)]
    assert len(tab)==len(ref) and all(round(Q*l)==round(Q*h)==n for (l,h),n in zip(ref,tab))
    for p,k in zip(range(PLO,PHI+1),cuts):
        n,j = divmod(p,B)
        assert p==127*B or n-127!=0 or j!=0
        x0,x1 = sorted(((n-127)*l2,(n-127)*h2))
        l,h = ref[j]
        if n==127 and j==0:
            assert k==key(SIGN) and l==h==0
        else:
            assert value(raw(k-1))<x0+l<=x1+h<value(raw(k))
    return len(tab),len(cuts)


def json_read(name):
    b = (HERE/name).read_bytes()
    return b,json.loads(b)


def iter_trace(fn,z):
    b = (HERE/fn).read_bytes()
    assert SHA(b)==z["gzip_sha256"]
    r = gzip.decompress(b)
    assert SHA(r)==z["raw_sha256"]
    q = r.splitlines()
    assert len(q)==z["rows"]
    return map(json.loads,q)


def ledgers(cuts,h,l):
    model, exact = {},{}
    for mode,p,s,e,sg,*st in iter_trace("host-regions.jsonl.gz",h["trace"]):
        assert pref(raw(s),cuts)==pref(raw(e-1),cuts)==p
        assert cuts[p-PLO]<=s<e<=cuts[p-PLO+1] and st[0]==e-s
        k = (p,s,e,sg)
        if mode=="wide":
            assert k not in model and len(st)==6
            model[k] = st
        else:
            assert mode=="exact" and k not in exact and k in model and len(st)==4
            assert st[:2]==model[k][:2] and p%B in h["exact_c"]["fixed_j"]
            exact[k] = st
    for sg,a,b in (("-",key((HI-1)|SIGN),key(LO|SIGN)+1),("+",key(LO),key(HI))):
        u = a
        v = [0]*6
        q = [0]*3
        for k in sorted(k for k in model if k[-1]==sg):
            _,s,e,_ = k
            assert u==s
            u = e
            v = [x+y if i<4 else max(x,y) for i,(x,y) in enumerate(zip(v,model[k]))]
            if k in exact:
                q = [x+y for x,y in zip(q,exact[k][:3])]
        assert u==b and v==h["model"]["counts_total_unsure_prefix_carry_binade_carry_maxR_maxU"][sg]
        assert q==h["exact_c"]["counts_total_fallback_unsafe_mismatch"][sg]
    res = {}
    counts = defaultdict(Counter)
    selected = Counter()
    for a,w,p,kind,y,n,c in iter_trace("gift-trace.jsonl.gz",l["trace"]):
        assert (a,w) not in res and p==pref(int(w,16),cuts)
        res[a,w]=y,kind
        sg = "-" if int(w,16)>>31 else "+"
        counts[a,kind+sg][str(n)]+=1
        if c is not None and int(y,16)>1:
            selected["hits"]+=1
            selected["faster"]+=n<c
    assert all(res["rv32im" if a=="thumbv6m" else "thumbv6m",w]==z for (a,w),z in res.items())
    for a,v in l["targets"].items():
        assert SHA((HERE/f"gift-{a}.s").read_bytes())==v["assembly_sha256"]
        for k,z in v["instructions"].items():
            assert counts[a,k]==z["hist"] and sum(counts[a,k].values())==z["n"]
    assert selected["faster"]==sum(z["faster"] for v in l["paired"].values() for z in v.values())
    assert selected["hits"]==sum(z["hit"] for v in l["paired"].values() for z in v.values())
    return dict(selected)


def check_round(w,y):
    X = value(w)
    fl = log_any((value(y)+value(y-1))/2)
    fu = log_any((value(y)+value(y+1))/2)
    assert fl[1]<X<fu[0]
    return {"input":hx(w),"correct":hx(y),"distance_above_lower_log_midpoint_lb":str(X-fl[1]),
            "distance_below_upper_log_midpoint_lb":str(fu[0]-X)}


def main():
    start = t.stamp()
    pinned()
    syn,cuts,ph = load()
    hb,h = json_read("host.json")
    lb,l = json_read("layout.json")
    assert h["synth_sha256"]==l["synth_sha256"]==ph
    for f,z in (h["sources_sha256"]|{"layout.py":l["driver_sha256"]}).items():
        assert SHA((HERE/f).read_bytes())==z
    n,n2 = audit_prefixes(cuts)
    sel = ledgers(cuts,h,l)
    fs = []
    for v in h["exact_c"]["unguarded_counterexample"].values():
        w,y,g = (int(v[k],16) for k in ("input","exact_c","unguarded"))
        assert g==y+1
        fs.append(check_round(w,y)|{"unguarded":hx(g),"prefix":v["prefix"]})
    # A true output below the power-of-two seam may still round across it.
    w = 0xbf317218
    p = pref(w,cuts)
    assert p%B==B-1 and p//B-127==-2
    assert value(w)<log_any(F(1,2))[0]
    c = check_round(w,0x3f000000)
    assert any(x[:4]==[hx(w),p,c["correct"],c["correct"]] for x in l["natural_binade_rounding_carries"])
    r = {"start":start,"end":t.stamp(),"synth_sha256":ph,"host_sha256":SHA(hb),"layout_sha256":SHA(lb),
         "source_sha256":SHA((HERE/"audit.py").read_bytes()),"all_log_table_entries_independently_replayed":n,
         "all_gift_inverse_thresholds_independently_replayed":n2,"unguarded_midpoint_witnesses":fs,
         "binade_round_up_even_before_real_seam":c,"paired_development_counts":sel}
    (HERE/"audit.json").write_bytes((json.dumps(r,indent=2)+"\n").encode("ascii"))
    print({k:v for k,v in r.items() if "witness" not in k and k!="binade_round_up_even_before_real_seam"})


if __name__=="__main__":
    main()
