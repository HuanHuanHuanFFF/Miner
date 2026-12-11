"""Independent bottom-up CF, literal odd-grid witnesses and trace replay."""
from collections import Counter,defaultdict
from contextlib import ExitStack
from fractions import Fraction as F
import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from common import HERE,t,SHA,hx,S,SIGN
from screen import rne


def tail(u,n):
    v = F(2*n-1)
    for j in range(n-1,0,-1):
        v=2*j-1+u*u/v
    return u/v


def bound(z,n,halve):
    u=z/(2 if halve else 1)
    a,b = sorted(min(F(1),tail(u,k)) for k in (n-1,n))
    if halve:
        a=2*a/(1+a*a)
        b=2*b/(1+b*b)
    return [(a,b),((1+a)/2,(1+b)/2),((1-b)/2,(1-a)/2)]


def load(name):
    x=(HERE/(name+".json")).read_bytes()
    return json.loads(x),SHA(x)


def trace(name,m):
    h=(HERE/(name+".jsonl.gz")).read_bytes()
    assert SHA(h)==m["gzip_sha256"]
    b=gzip.decompress(h)
    assert SHA(b)==m["raw_sha256"]
    ls=b.splitlines()
    assert len(ls)==m["rows"]
    return map(json.loads,ls)


def verify_traces(h):
    writes=defaultdict(Counter)
    ready={}
    times=Counter()
    for a,f,w,p,q,c,k in trace("pair-layout",h["target_trace"]):
        assert (a,f,w) not in ready
        ready[a,f,w]=(p,q)
        kind="pair_ready" if q else "outside"
        writes[a,f,kind][str(c)]+=1
        if k is not None and q:
            times["paired"]+=1
            times["pair_only_faster"]+=c<k
    assert all(ready["rv32im" if a=="thumbv6m" else "thumbv6m",f,w]==q for (a,f,w),q in ready.items())
    for a,v in h["layout"].items():
        assert SHA((HERE/f"producer-{a}.s").read_bytes())==v["asm_sha256"]
        for f,d in v["input_pair_exit_paths"].items():
            assert all(writes[a,f,k]==z["hist"] for k,z in d.items())
    hs=h["host_numeric"]
    bins=[Counter() for _ in range(4)]
    last=None
    geometry=hs["tanh_magnitude_full_tile_bases"]
    words=hs["tile_words"]
    nums=0
    for w,p,q,*row in trace("native-tiles",h["projection_trace"]):
        j,x=divmod(nums,words)
        assert int(w,16)==int(geometry[j],16)+x
        for j,(exact,unsafe,ok) in enumerate(row):
            bins[j]["n"]+=1
            bins[j]["offline_certified"]+=ok
            bins[j]["unguarded_mismatch"]+=exact!=unsafe
        nums+=1
        last=(w,p,q)
    assert bins==hs["per_tanh_pos_sig_pos_sig_neg_tanh_neg"] and nums==len(geometry)*words
    w,p,q=last
    d=p*p+q*q
    assert w=="407fffff" and d.bit_length()==65
    return dict(times),{"raw_tanh":w,"P":p,"Q":q,"after_doubling_D_bits":d.bit_length(),
                        "after_sigmoid_D_bits":(2*d).bit_length()}


def odd_witness(ref,z,k):
    # Deep rational enclosure only as an offline witness, not a new candidate.
    l,h=bound(z,24,True)[2]
    a=int(l*(1<<k))|1
    b=int(h*(1<<k))|1
    v0,v1=int(l*(1<<(k+1)))|1,int(h*(1<<(k+1)))|1
    assert a==b and v0==v1
    w=rne(2*z)|SIGN
    v=rne(l)
    fail=rne(F(a,1<<k))
    assert v==rne(h)==ref(w)==rne(F(v0,1<<(k+1))) and v!=fail
    return {"input":hx(w),"Q_odd_fail":k,"literal_odd":hex(a),"incorrect_rne":hx(fail),
            "exact_c":hx(v),"restored_with_Q_one_larger":True}


def main():
    ts=t.stamp()
    s,sha=load("screen")
    h,hsha=load("check")
    assert h["screen_sha256"]==sha
    for n in ("eik.h","template.c"):
        assert SHA((t.RUNTIME/n).read_bytes())==t.HASH[n]
    for n,z in s["sources_sha256"].items():
        assert SHA((HERE/n).read_bytes())==z
    terms=0
    for r in s["finite_convergence_receipts"]:
        for kind,halve in (("direct",False),("single_double",True)):
            for i,l in enumerate(r[kind]):
                m=l["min_max_depth_of_adjacent_pair"]
                lo,hi=bound(F(r["z"]),m,halve)[i]
                failure=bound(F(r["z"]),m-1,halve)[i]
                assert lo<=hi and hi-lo==F(l["accepted_width"])
                assert hx(rne(lo))==hx(rne(hi))==l["certified_word"]
                assert list(map(lambda f:hx(rne(f)),failure))==l["one_term_less_rne_endpoints"]
                assert rne(failure[0])!=rne(failure[1])
                terms+=1
    times,wide=verify_traces(h)
    with TemporaryDirectory(prefix=".lc-odd-",dir=HERE) as td,ExitStack() as stack:
        ref=t.compile_dll(Path(td),t.RUNTIME/"template.c","exact")
        stack.callback(t.release,ref)
        sig=t.unary(ref,"eik_sigmoid")
        cases=[odd_witness(sig,F(4)-F(3,1<<22),36),odd_witness(sig,F(8)-F(1,1<<21),48)]
    log={"start":ts,"end":t.stamp(),"screen_sha256":sha,"check_sha256":hsha,
         "source_sha256":SHA((HERE/"audit.py").read_bytes()),
         "min_term_cases_replayed_bottom_up":terms,"paired_development_trace_counts":times,
         "edge_exact_integer_products_of_approximate_Q32_pair":wide,"literal_odd_counterexamples":cases}
    (HERE/"audit.json").write_bytes((json.dumps(log,indent=2)+"\n").encode("ascii"))
    print(json.dumps(log,indent=2))


if __name__=="__main__":
    main()
