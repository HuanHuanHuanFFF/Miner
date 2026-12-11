"""Independent exact-c recheck of cuts and canonical negacyclic residues."""
from collections import Counter,defaultdict
from contextlib import ExitStack
from decimal import Decimal,localcontext
from fractions import Fraction as F
import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from common import HERE,t,SHA,hx,pinned,N,BASES,WARP_BITS,B,MASK
from screen import load


def analytic(w,binade):
    u=w&0x7fffffff
    x=F((u&0x7fffff)+2**23)*F(2)**((u>>23)-150)
    with localcontext(prec=80):
        a=Decimal(-x.numerator)/Decimal(x.denominator)
        assert F(a)==-x
        e=a.exp()
        return tuple(F(f)*F(2)**(23-binade) for f in (e.next_minus(),e.next_plus()))


def lifts(m,s):
    a,b=m
    q=[a[0]-x for x in a]
    k=N-1
    mwin=1<<17
    h=1<<15
    warp_span=(1<<WARP_BITS)-1
    assert len(q)==N and q[0]==0
    assert all(v in (3,4) for v in (q[i+1]-q[i] for i in range(k)))
    # Modular relaxation too: v's differences lie in [-warp_span,+warp_span].
    # Thus the first adjacent difference fixes a unique representative of s;
    # all subsequent deltas differ from the first by at most one (or by at
    # most three with the optional monotone one-step lower-channel carry).
    assert 2*(warp_span+3)<mwin
    assert (h-1)*k<h*(h-1)  # floor carry change strictly less than B=2^h_bits.
    assert min(q[-1],4*k-q[-1])>warp_span+1
    assert a[0]>>23==b[0]>>23 and b[0]-b[-1]>=mwin
    parity=[]
    for l,r in ((0,2),(4,6)):
        assert (l-r)%2==0 and (q[r]-q[l])%2==1
        parity.append({"offsets":[l,r],"exact_c_words":[hx(a[l]),hx(a[r])],"rank_difference":q[r]-q[l]})
    e=(a[0]>>23)-127
    e0,e1=analytic(BASES[0],e)
    f0,f1=analytic(BASES[0]+2,e)
    d=(e0-f1,e1-f0)
    p0,p1=map(F,s["ordinary_slice_veto"]["integer_phase_test_two_word_forward_difference_bounds"])
    assert p0<d[0]<=d[1]<p1
    assert F(53,8)+F(2,h)<d[0]<=d[1]<F(55,8)-F(2,h)
    return q,{"allow_constant_joint_leakage_implies_each_is_constant":True,
              "ordinary_veto_also_with_integer_rank_window_mod_2p17":True,
              "if_lower_fraction_used_as_one_round_carry":parity,
              "phase_small_bias_lower_channel_difference_bound":str(F(2,h)),
              "nearest_multiple_of_4_at_right_end_disagreement":min(q[-1],4*k-q[-1])}


def folded(q,d):
    records=d["negacyclic"]["same_row_low32_collision"]
    def pack(r,v,s,c):
        a=r+B*v
        g=c+B*s
        x=r*c-s*v
        y=s*r+c*v
        assert 0<=a<=MASK and 0<=g<=MASK and 0<=y<B and abs(x)<=B//2-2
        prod=a*g
        m=(prod%(B*B+1)+B//2)//B % B
        assert y==m
        return prod,y
    x0,y0=pack(*(records[0][k] for k in ("r","v","s","c")))
    x1,y1=pack(*(records[1][k] for k in ("r","v","s","c")))
    assert x0&MASK==x1&MASK and [y0,y1]==[100,32868]
    vmax=0
    minreal=maxreal=0
    for r,R in enumerate(q):
        v=R-3*r
        x,y=pack(r,v,3,1)
        assert y==R
        vmax=max(vmax,v)
        minreal=min(minreal,r-3*v)
        maxreal=max(maxreal,r-3*v)
    assert [0,vmax]==d["negacyclic"]["gift_warp_min_max"]
    assert [minreal,maxreal]==d["negacyclic"]["real_channel_min_max"]
    return {"canonical_mod_B2_plus_1_full_fixture_count":len(q),
            "same_coefficient_low32_collision":{"word":hx(x0&MASK),"diag":[y0,y1]}}


def replay(h,q,m):
    g=(HERE/"isolation-trace.jsonl.gz").read_bytes()
    assert SHA(g)==h["trace"]["gzip_sha256"]
    r=gzip.decompress(g)
    assert SHA(r)==h["trace"]["raw_sha256"]
    trt=defaultdict(Counter)
    natural={}
    diag=defaultdict(list)
    for line in r.splitlines():
        a,f,words,y,c,tag=json.loads(line)
        args=list(map(lambda s:int(s,16),words))
        o=int(y,16)
        trt[a,f,tag][str(c)]+=1
        if f.startswith("gift_") and tag=="body":
            j=args[0]-BASES[0]
            assert 0<=j<N and args[1]==q[j]-3*j and m[0][j]==o
            if len(args)==3:
                assert args[2]==3*B+1
            natural.setdefault((a,f),set()).add(j)
        if f=="negacyclic17" and len(diag[a])<2:
            diag[a].append(o)
    for a,d in h["targets"].items():
        assert SHA((HERE/f"probe-{a}.s").read_bytes())==d["asm_sha256"]
        assert diag[a]==[100,32868]
        for f,z in d["paths"].items():
            for k,w in z.items():
                assert trt[a,f,k]==w["hist"] and sum(trt[a,f,k].values())==w["n"]
            if f.startswith("gift_"):
                assert len(natural[a,f])==N
    assert sum(sum(c.values()) for c in trt.values())==h["trace"]["rows"]
    return sum(map(len,natural.values()))


def main():
    st=t.stamp()
    doc,m,ds=load()
    hb=(HERE/"check.json").read_bytes(); h=json.loads(hb)
    assert h["screen_sha256"]==ds
    pinned()
    q,mixed=lifts(m,doc)
    f=folded(q,doc)
    a=replay(h,q,m)
    pairs=((0,0),(0,2),(0,4),(0,6),(0,N-1),(1,0),(1,N-1))
    with TemporaryDirectory(prefix=".pd-audit-",dir=HERE) as td,ExitStack() as stack:
        lib=t.compile_dll(Path(td),t.RUNTIME/"template.c","exact")
        stack.callback(t.release,lib)
        exp=t.unary(lib,"eik_exp")
        for i,r in pairs:
            assert exp(BASES[i]+r)==m[i][r]
    out={"start":st,"end":t.stamp(),"driver_sha256":SHA((HERE/"audit.py").read_bytes()),
         "screen_sha256":ds,"check_sha256":SHA(hb),"pinned_witnesses_rechecked":len(pairs),
         "whole_tile_raw_entry_ideal_fixture_isa_rechecks":a,
         "ordinary_extension":mixed,"folded_recheck":f}
    (HERE/"audit.json").write_bytes((json.dumps(out,indent=2)+"\n").encode("ascii"))
    print(json.dumps(out,indent=2))


if __name__=="__main__":
    main()
