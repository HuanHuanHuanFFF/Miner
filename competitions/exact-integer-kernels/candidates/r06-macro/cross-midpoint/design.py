"""Exact rational contracts and fixed, seedless test packets; no runtime producer."""

from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from fractions import Fraction as F
import json
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(HERE.parent/"curvature-atlas"))
from screen import p2, exp_box

FN=("sigmoid","tanh","exp")
Q,U,M=1<<30,1<<32,1<<23
BASE=0x3d000000
END=0x41800000


def digest(x): return sha256(x).hexdigest()


def save(path,o): path.write_bytes((json.dumps(o,indent=2)+"\n").encode("ascii"))


def lg(x):
    e=x.numerator.bit_length()-x.denominator.bit_length()
    return e-(x<p2(e))


def nearest_bounds(l,h):
    n=round((l+h)/2)
    assert n-F(1,2)<l<=h<n+F(1,2),(n,l,h)
    return n


def abs_value(w):
    a=(w>>23)&255
    assert 0<a<255
    return (M+(w&(M-1)))*p2(a-150)


def rank(x):
    e=lg(x)
    return ((e+126)<<23)+round(x/p2(e-23))


def value(w):
    return abs_value(w)


def verify_bounds():
    # m is RN of the exact normalized E significand in Q30.
    # r = m>>n is a downward truncation after RN; its true difference can
    # have either sign but |error| < 1 + .5/2^n <= 1.25.
    eq=F(5,4)
    half=eq/2+F(1,2)
    errors={
        "sigmoid+":eq*(2*M)+half,
        "sigmoid-":F(1,2)*(1<<24)+eq*(2*M)+half,
        "tanh":F(1,2)*(1<<28)+1+eq*(2*M)+half,
        "exp+":F(1,2)*(2*M)+F(3,4),
        "exp-":F(1,2)*(1<<23),
    }
    guards={"sigmoid+":1<<25,"sigmoid-":1<<25,"tanh":167772162,"exp+":1<<24,"exp-":1<<24}
    for key,g in guards.items():
        assert errors[key]<g and F(7,8)*(2*Q)+g < 1<<31 and g < Q//2
        assert -(2*Q)//2+g > -(1<<31) and (1<<31)-Q//2+g < 1<<31
    return {k:{"rational_error":str(errors[k]),"integer_margin":g} for k,g in guards.items()}


BOUNDS=verify_bounds()


@lru_cache(maxsize=16384)
def packet_truth(w,fn):
    a=abs_value(w)
    assert F(1,32)<=a<16
    z=a*2 if fn=="tanh" else a
    el,eh=exp_box(-z)
    n=-lg(el)
    assert 1<=n<=47 and p2(-n)<=el<eh<p2(1-n)
    m=nearest_bounds(el*(Q<<n),eh*(Q<<n))
    assert Q<=m<=2*Q
    neg=w>>31
    def h(e):
        if fn=="sigmoid": return e/(1+e) if neg else 1/(1+e)
        if fn=="tanh": return (1-e)/(1+e)
        return e if neg else 1/e
    fl,fh=sorted((h(el),h(eh)))
    ref=rank(fl)
    assert ref==rank(fh)
    sign=neg<<31 if fn=="tanh" else 0
    return m,n,fl,fh,ref|sign,el,eh


def chart(w,fn):
    return fn if fn=="tanh" else fn+("-" if w>>31 else "+")


def projection(w,fn,c,m,n):
    """Unbounded integer center lift (not truncated), denominator, bound."""
    k=(c&(M-1))|M
    s=150-((c>>23)&255)
    key=chart(w,fn)
    if fn=="exp":
        d=Q if w>>31 else m
        num=(m<<23) if w>>31 else (Q<<24)  # exp+ dyadic exponent supplied; low numerator is zero
    else:
        d=Q+(m>>n)
        if key=="sigmoid+":
            num=Q<<s
        elif key=="sigmoid-":
            assert s-n in (23,24),(hex(w),hex(c),s,n)
            num=m<<(s-n)
        else:
            fact=(m<<(s-n)) if s>=n else m>>(n-s)
            num=(Q<<s)-fact
    return num-k*d,d,BOUNDS[key]["integer_margin"]


def low_model(w,fn,c,m,n):
    if not (c&(M-1)): return 0,"seam"
    z,d,b=projection(w,fn,c,m,n)
    z=(z+(1<<31)) % U - (1<<31)
    diff=abs(z)-d//2
    if abs(diff)<=b: return 0,"ambiguous"
    if diff<0: return c,"unchanged"
    return c+(1 if z>0 else -1),"adjacent"


def scenarios(w,fn):
    m,n,l,h,y,el,eh=packet_truth(w,fn)
    # Deterministic phase offset, not data fitting. Native reference is
    # independent of the two candidate choices and of the enclosure code.
    ulp=p2(((y>>23)&255)-150)
    q=(F(-3,8),F(3,8))[(w^(w>>9))&1]
    alt=rank((l+h)/2 + q*ulp) | (y&0x80000000)
    for label,c in (("oracle_rank",y),("inexact_rank",alt)):
        t=p2(((c>>23)&255)-150)
        if max(abs(l-value(c)),abs(h-value(c)))>F(7,8)*t:
            assert label=="inexact_rank"
            continue # a perturbation across an unequal-spacing seam is not a legal packet
        out,route=low_model(w,fn,c,m,n)
        if route!="seam":
            k=(c&(M-1))|M
            sz=150-((c>>23)&255)
            a,d,g=projection(w,fn,c,m,n)
            if chart(w,fn)=="exp+":
                assert sz+n==24  # exact E has normalized m>1, and seam not supplied
            if chart(w,fn)=="exp-":
                assert sz-n==23
            D0,D1=(Q*el*p2(n),Q*eh*p2(n)) if chart(w,fn)=="exp+" else (
                (F(Q),F(Q)) if chart(w,fn)=="exp-" else (Q*(1+el),Q*(1+eh)))
            delta=[dd*(yy/t-k) for dd in (D0,D1) for yy in (l,h)]
            assert max(abs(a-j) for j in delta) < g
            assert -(1<<31)<a<1<<31
            # The high-rank phase consumes the original full product.
            # Give it free only to the ideal exact-dyadic microbenchmark.
            phase=(a+(c&255)*d) % U
            ideal=c if 2*abs(a)<d else 0
        else:
            phase,d,ideal=0,Q,0
        assert not out or out==y
        yield label,c,m,n,out,route,phase,d,ideal,y
