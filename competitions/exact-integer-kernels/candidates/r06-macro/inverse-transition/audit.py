"""Independently check forward intervals and inverse interpolant impossibility."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
import gzip
from hashlib import sha256
import json
from math import prod
from pathlib import Path
from time import monotonic

HERE=Path(__file__).resolve().parent
Q=1<<192
L=1<<23
LO,HI=0x3d000000,0x41800000
MODES=("exp+","exp-","sigmoid+","sigmoid-","tanh")


def sha(x):
    return sha256(x).hexdigest()


def exp_box(w,dbl):
    # Reduce exact x/32 (or 2*x/32), sum 64 terms with outward rounding,
    # bound the residual geometrically, then raise both endpoints to 32.
    z=((w&(L-1))+L)<<(192+(w>>23)-150-5+dbl)
    assert 0<z<=Q
    a=b=s=t=Q
    for k in range(1,65):
        n=Q*k
        a=a*z//n
        b=-(-b*z//n)
        s+=a
        t+=b
    # From term 65 onward the ratio is <= 1/66, and 66/(65^2) < 1/64.
    assert 66*64<65*65
    t+=-(-b*z//(64*Q))
    for _ in range(5):
        s=s*s//Q
        t=-(-t*t//Q)
    return s,t


@lru_cache(maxsize=12000)
def outputs(w,f):
    l,h=exp_box(w,int(f=="tanh"))
    if f=="exp+":
        lo,hi=(l,Q),(h,Q)
    elif f=="exp-":
        lo,hi=(Q,h),(Q,l)
    elif f=="sigmoid+":
        lo,hi=(l,Q+l),(h,Q+h)
    elif f=="sigmoid-":
        lo,hi=(Q,Q+h),(Q,Q+l)
    else:
        lo,hi=(l-Q,l+Q),(h-Q,h+Q)
    return F(*lo),F(*hi)


def power(j):
    return F(2)**j


def real(w):
    return ((w&(L-1))+L)*power((w>>23)-150)


def rne(w,f,k):
    lo,hi=outputs(w,f)
    assert (real(k-1)+real(k))/2<lo<=hi<(real(k)+real(k+1))/2,(hex(w),f,hex(k))


def audit():
    t=monotonic()
    p=(HERE/"screen.json").read_bytes()
    s=json.loads(p)
    assert sha((HERE/"screen.py").read_bytes())==s["driver_sha256"]
    assert sha((HERE/"SCREEN.md").read_bytes())==s["freeze_sha256"]
    z=(HERE/"witnesses.jsonl.gz").read_bytes()
    plain=gzip.decompress(z)
    assert sha(z)==s["gzip_sha256"] and sha(plain)==s["raw_sha256"]
    u=z0=0
    old={}
    counts=Counter()
    minslack=None
    first={}
    for name,(a,b) in ((f,r["output_word_extremes"]) for f,r in s["rows"].items()):
        l,h=[int(x,16) for x in (a,b)]
        if name.endswith("-"):
            l,h=h,l
        rne(LO,name,l)
        rne(HI-1,name,h)
        z0+=2
    for line in plain.splitlines():
        f,r,ts,a,v,w,outputs_words=json.loads(line)
        r=list(map(lambda x:int(x,16),r))
        ts=list(map(lambda x:int(x,16),ts))
        assert len(r)==len(ts)==len(a)==len(outputs_words)==4
        assert all(x<y for x,y in zip(r,r[1:])) and (r[0]>>16)==(r[-1]>>16)
        assert r[0]>old.get(f,-1)
        old[f]=r[-1]
        span=[int(s0,16) for s0 in s["rows"][f]["output_word_extremes"]]
        assert span[0]<=r[0]<r[-1]<span[1]
        # Independent proof: combine the first three input windows using
        # Lagrange interpolation at the fourth, rather than comparing a dot product.
        ws=[prod(F(r[3]-r[j],r[i]-r[j]) for j in range(3) if i!=j) for i in range(3)]
        pieces=[sorted((a*(t-1),a*t)) for a,t in zip(ws,ts[:3],strict=True)]
        lo,hi=sum(a for a,b in pieces),sum(b for a,b in pieces)
        assert hi<ts[-1]-1 or lo>ts[-1]
        slack=max(lo-ts[-1],ts[-1]-1-hi)
        if minslack is None or slack<minslack:
            minslack=slack
        assert all(sum(k*x**j for k,x in zip(a,r,strict=True))==0 for j in range(3))
        assert sum(k*h for k,h in zip(a,ts,strict=True))==v and abs(v)>w==sum(k for k in a if k>0)
        for j,n,pair in zip(r,ts,outputs_words,strict=True):
            assert LO<n<HI
            lo0,hi0=outputs(n-1,f)
            lo1,hi1=outputs(n,f)
            cut=(real(j)+real(j+1))/2
            if f.endswith("-"):
                assert hi1<cut<lo0
            else:
                assert hi0<cut<lo1
            for wn,K in zip((n-1,n),pair,strict=True):
                rne(wn,f,int(K,16))
                u+=1
        if f not in first:
            first[f]={"r":[f"{k:08x}" for k in r],"T":[f"{k:08x}" for k in ts],"slack_input_words":str(slack)}
        counts[f]+=1
    assert counts=={m:r["vetoed_tiles"] for m,r in s["rows"].items()}
    n=sum(counts.values())
    assert n==s["disjoint_certificates"] and u==8*n
    assert u+z0==s["whole_finite_reference_calls"]
    assert n+len(MODES)==s["literal_piece_lower_bound"]
    return {"driver_sha256":sha(Path(__file__).read_bytes()),"screen_sha256":sha(p),
            "witness_gzip_sha256":sha(z),"independent_RNE_words":u+z0,"independent_adjacent_switch_words":u,
            "disjoint_certificates":dict(counts),"least_Lagrange_disjoint_gap_in_input_word_units":str(minslack),
            "first_by_projection":first,"piece_count_lower_bound":n+len(MODES),
            "literal_bytes_at_two_per_piece":2*(n+len(MODES)),
            "literal_bytes_at_eight_per_piece":8*(n+len(MODES)),
            "wall_seconds":round(monotonic()-t,3)}


if __name__=="__main__":
    d=audit()
    (HERE/"audit.json").write_bytes((json.dumps(d,indent=2)+"\n").encode("ascii"))
    print("PASS",d["independent_RNE_words"],d["disjoint_certificates"],"literal 2B/piece",d["literal_bytes_at_two_per_piece"])
