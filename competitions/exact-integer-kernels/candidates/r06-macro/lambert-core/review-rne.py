"""Recheck whether the exact convergents, independent of Q32, settle their upper tile."""

from collections import Counter
from fractions import Fraction as F
import ctypes as ct
import importlib.util
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REF = HERE.parent/"cyclic-rank/screen.py"
spec = importlib.util.spec_from_file_location("lambert_review_exact",REF)
ref = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ref)


def cont(u, n):
    b = F(2*n-1)
    s = u*u
    for k in range(n-1,0,-1):
        b = 2*k-1+s/b
    return u/b


def signeg(k):
    return (1-k)**2/(2*(1+k*k))


def rn(z):
    # This whole tile and all compared convergents are in binade -12.
    i,t=divmod(z*(1<<35),1)
    assert 1<<23 <= i < (1<<24)-1
    return (114<<23) + i + (t>F(1,2) or (t==F(1,2) and i&1))


def exp_interval(x):
    # Direct, positive rational exp series, independent of the continuants.
    t=s=F(1)
    for n in range(1,65):
        t*=x/n
        s+=t
    hi=s+t*x/65/(1-x/66)
    return s,hi


def exact_interval(x):
    a,b=exp_interval(x)
    return 1/(1+b),1/(1+a)


def normal_rn(r):
    assert r>=0
    if r==0:
        return 0
    e = r.numerator.bit_length()-r.denominator.bit_length()
    e -= r<F(2)**e
    assert -126<=e<=127
    return ((e+126)<<23)+round(r*F(2)**(23-e))


def shallow_double_witness():
    w=0x401cc471
    x=F((w&0x7fffff)+0x800000,1<<22)
    lo,hi=(cont(x/2,n) for n in (2,1))
    assert 0<lo<1<hi
    h=lambda r: 2*r/(1+r*r)
    unsafe=[normal_rn(h(r)) for r in (lo,hi)]
    assert unsafe==[0x3f7ad3e7]*2
    a,b = exp_interval(2*x)
    exact=[normal_rn((r-1)/(r+1)) for r in (a,b)]
    assert exact==[0x3f7c3632]*2
    c,d = [normal_rn(h(r)) for r in (lo,min(hi,F(1)))]
    assert c<exact[0]<d
    return {"raw_tanh":f"{w:08x}","without_clipping_both_equal":f"{unsafe[0]:08x}",
            "correct_from_independent_Taylor":f"{exact[0]:08x}",
            "valid_rounded_enclosure_after_clipping":[f"{c:08x}",f"{d:08x}"]}


def old_term_receipts():
    raw=(HERE/"screen.json").read_bytes()
    rows=json.loads(raw)["finite_convergence_receipts"]
    count=0
    for row in rows:
        z=F(row["z"])
        for doubled in (False,True):
            key="single_double" if doubled else "direct"
            u=z/(1+doubled)
            for k,cell in enumerate(row[key]):
                n=cell["min_max_depth_of_adjacent_pair"]
                for m in (n-1,n):
                    a,b=sorted(cont(u,j) for j in (m-1,m))
                    a,b=max(a,F(0)),min(b,F(1))
                    assert a<=b
                    if doubled:
                        a,b=[2*r/(1+r*r) for r in (a,b)]
                    l,h=((a,b),((1+a)/2,(1+b)/2),((1-b)/2,(1-a)/2))[k]
                    w=[f"{normal_rn(v):08x}" for v in (l,h)]
                    if m==n:
                        assert w==[cell["certified_word"]]*2 and h-l==F(cell["accepted_width"])
                    else:
                        assert w==cell["one_term_less_rne_endpoints"] and w[0]!=w[1]
                count+=1
    assert count==48
    return count,ref.sha(raw)


def main():
    start=0x40fff000
    n=1<<12
    out=np.empty(n,dtype="<u4")
    assert ref.sha(REF.read_bytes())=="7dd85b1d6f4a59a6ceb736cca2357e5fe67bd06872cff48a14f7481ec3c37b96"
    with ref.build() as (f, env):
        f(3,start,n,out.ctypes.data_as(ct.POINTER(ct.c_uint32)))
    events=Counter()
    witnesses=[]
    for i, correct in enumerate(map(int,out)):
        w=start+i
        u=F((w&0x7fffff)+0x800000,1<<23)
        l,h=map(rn,(signeg(cont(u,9)),signeg(cont(u,8))))
        assert l<=correct<=h
        events["ambiguous_exact_8_9"]+=l!=h
        events["wrong_when_taking_exact_9"]+=l!=correct
        if l!=correct:
            a,b=map(rn,(signeg(cont(u,13)),signeg(cont(u,12))))
            c,d=map(rn,exact_interval(4*u))
            assert a==b==c==d==correct and l<h
            witnesses.append({"word":f"{w|0x80000000:08x}","K8":f"{h:08x}",
                              "K9":f"{l:08x}","RNE_exact_c_and_independent_Taylor":f"{correct:08x}"})
    assert events=={"ambiguous_exact_8_9":385,"wrong_when_taking_exact_9":4}
    count,sha=old_term_receipts()
    r={"scope":"exact rational convergents, one tanh double-angle, negative sigmoid",
       "negative_sigmoid_half_open_raw_domain":[f"{start|0x80000000:08x}",f"{(start+n)|0x80000000:08x}"],
       "fixed_exact_c_calls":n,"raw_output_word_stream_sha256":ref.sha(out.tobytes()),
       "reference":env,"counters":dict(events),"rational_taylor_rechecked":witnesses,
       "shallow_tanh_counterexample_if_not_clipping":shallow_double_witness(),
       "clipped_receipts_independently_rechecked":count,"old_screen_sha256":sha}
    (HERE/"review-rne.json").write_bytes((json.dumps(r,indent=2)+"\n").encode("ascii"))
    print(json.dumps(r["counters"]))


if __name__=="__main__":
    main()
