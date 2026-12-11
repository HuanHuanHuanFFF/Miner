"""Exact affine projections, chart cut, and independent rational checks."""
from collections import Counter
from decimal import Decimal,localcontext
from fractions import Fraction as F
import json

from common import HERE,t,SHA,hx,M,SIGN,SELECT

P2=lambda e:F(2)**e


def unword(w):
    e=(w>>23)&255
    assert e<255
    p=(w&0x7fffff)+(M if e else 0)
    return p*P2(max(e,1)-150)*(-1 if w&SIGN else 1)


def exponent(x):
    e=x.numerator.bit_length()-x.denominator.bit_length()
    return e-(x<P2(e))


def word(x):
    assert x>=0
    if x<P2(-126):
        return round(x*P2(149))
    e=exponent(x)
    assert -126<=e<=127
    return ((e+126)<<23)+round(x*P2(23-e))


def log_unit(a):
    assert 1<=a<=2
    u=(a-1)/(a+1)
    z=u*u
    p=u; acc=F(0)
    for k in range(80):
        acc+=2*p/(2*k+1)
        p*=z
    return acc,acc+2*p/(161*(1-z))


def log_box(a):
    e=exponent(a)
    u,v=log_unit(a/P2(e))
    f,g=sorted(e*x for x in log_unit(F(2)))
    return f+u,g+v


def cut(a):
    l,h=log_box(a)
    assert l>0
    w=word(l)
    assert w==word(h)
    if unword(w)<l:
        w+=1
    assert unword(w-1)<l<=h<unword(w)
    return w


# Native identity for the omitted pairs. Others round alpha*2**k to
# an integer, then add/subtract that integer from a fixed raw base.
AFFINE={
    ("T","plus"):(23,0x3f000000,1),
    ("T","minus"):(24,0x3f000000,-1),
    ("D","plus"):(24,0x3f800000,-1),
    ("D","tanh"):(25,0x3f800000,-1),
}


def scaled(a,k):
    e=a>>23
    m=(a&0x7fffff)+(M if e else 0)
    d=150-max(e,1)-k
    if d<=0:
        return m<<(-d),0,False
    if d>24:
        return 0,0,False
    f=m>>d
    mask=1<<(d-1)
    v=m&((mask<<1)-1)
    return f, v-mask, v==mask


def proj(chart,a,fn,side=0):
    p=AFFINE.get((chart,fn))
    if p is None:
        return a,False
    k,base,s=p
    q,d,need=scaled(a,k)
    # side=0 deliberately gives the ordinary second, ties-even round.
    advance=(side>0 if side else bool(q&1)) if need else d>0
    return base+s*(q+advance),need


def values(chart,a):
    if chart=="T":
        return (a,(1+a)/2,(1-a)/2)
    return (1-2*a,1-a,a)


def enclosed(z):
    if z==0:
        return ((F(0),F(0)),(F(1,2),F(1,2)),(F(1,2),F(1,2)))
    assert 0<z<=110
    with localcontext(prec=205):
        d=Decimal(-z.numerator)/Decimal(z.denominator)
        assert F(d)==-z
        y=d.exp()
        a,b=F(y.next_minus()),F(y.next_plus())
    return (((1-b)/(1+b),(1-a)/(1+a)),(1/(1+b),1/(1+a)),(a/(1+a),b/(1+b)))


def math_words(z):
    re=enclosed(z)
    seq=tuple(word(l) for l,h in re)
    assert seq==tuple(word(h) for l,h in re)
    return seq,re


def analytic_check(z,chart):
    seq,re=math_words(z)
    a=seq[0 if chart=="T" else 2]
    l,h=re[0 if chart=="T" else 2]
    x=unword(a)
    if x<l:side=1
    elif x>h:side=-1
    else:
        assert x==l==h
        side=0
    ans=tuple(proj(chart,a,i,side)[0] for i in SELECT)
    assert ans==seq
    return a,side,seq


def threshold_families():
    # Pick a complete tiling of *every* nonidentity midpoint by ranges
    # of the odd integer numerator. Within each such binade the rule
    # is only a left shift, not a sampled property.
    counts=[]
    for (chart,fn),(k,base,s) in AFFINE.items():
        lim=(1<<23) if (chart,fn) in (("T","minus"),("D","tanh")) else (1<<22)
        end=2*lim-1
        total=0
        for e in range(end.bit_length()):
            l=(1<<e)|1
            h=(1<<(e+1))-1
            assert h<=end
            total+=(h-l)//2+1
            for n in (l,h):
                q=(n-1)//2
                yn=F(n)*P2(-k-1)
                a=word(yn)
                assert unword(a)==yn
                ia=SELECT.index(fn)
                adjacent=(base+s*q,base+s*(q+1))
                assert (unword(adjacent[0])+unword(adjacent[1]))/2==values(chart,yn)[ia]
                assert proj(chart,a,fn,-1)==(adjacent[0],True)
                assert proj(chart,a,fn,+1)==(adjacent[1],True)
                assert sum(proj(chart,a,f)[1] for f in SELECT)==1
        assert total==lim and end.bit_length()<=24
        counts.append({"chart":chart,"projected":fn,"count":total,"rational_midpoints":f"odd*2^-{k+1}"})
    return counts


def cells():
    # Quotient tests from exact rational values on BOTH sides of the
    # power-of-two cell, including the normal/subnormal and zero edges.
    counts=Counter()
    for chart,cap in (("T",0x3f000000),("D",0x3e800000)):
        a={0,1,2,3,0x7ffffd,0x7ffffe,0x7fffff}
        for w in range(1,cap//M+1):
            p=w*M
            a.update(x for x in (p-2,p-1,p,p+1,p+2) if 0<=x<=cap)
        for n in a:
            v=unword(n)
            lo=(v+unword(n-1))/2 if n else v
            hi=(v+unword(n+1))/2
            for y,side in (((v+lo)/2,-1),((v+hi)/2,1)):
                if not 0<=y<=unword(cap):
                    continue
                assert word(y)==n
                p=values(chart,y)
                assert [proj(chart,n,i,side)[0] for i in SELECT]==list(map(word,p))
                counts[chart]+=1
    return dict(counts)


def wrong_chart():
    x=(F(1,2)+P2(-27),F(1,2)+3*P2(-27))
    y=(F(1,4)+P2(-28),F(1,4)+3*P2(-28))
    ret=[]
    for f,seq,i in (("T",x,2),("D",y,0)):
        a,b=seq
        assert word(a)==word(b)
        z=[word(values(f,q)[i]) for q in seq]
        assert z[0]!=z[1]
        ret.append({"misused_chart":f,"anchor":hx(word(a)),"side":1,"true_coordinates":list(map(str,seq)),
                    "different_projected_output_words":list(map(hx,z))})
    return ret


def main():
    ts=t.stamp()
    zc=cut(F(3))
    ns={}
    for w in range(zc-3,zc+4):
        c="T" if w<zc else "D"
        a,s,y=analytic_check(unword(w),c)
        ns[hx(w)]={"chart":c,"side":s,"anchor":hx(a),"out_T_plus_minus":list(map(hx,y))}
    info={"start":ts,"source_sha256":{f:SHA((HERE/f).read_bytes()) for f in ("common.py","proof.py")},
          "cut_z_raw_first_D":hx(zc),"cut_x_raw_tanh_first_D":hx(zc-M),
          "log3_series_bounds":list(map(str,log_box(F(3)))),
          "exact_all_nonidentity_midpoint_families":threshold_families(),
          "selected_native_power_and_zero_halfcells_audit":cells(),"actual_z_words_at_cut":ns,
          "wrong_chart_real_counterexamples":wrong_chart(),
          "deferred_side_scope":"All positive normal rounded D cells have preimage under z=log((1-D)/D) "
              "of width < 2^-22 in the D chart: (4/3)*2^-23/(1-2^-24). Hence at most one natural input "
              "z>=2, including all queried midpoint anchors in that domain. Underflow cells need no side."}
    info["end"]=t.stamp()
    (HERE/"proof.json").write_bytes((json.dumps(info,indent=2)+"\n").encode("ascii"))
    print(hx(zc),info["exact_all_nonidentity_midpoint_families"],ns)


if __name__=="__main__":
    main()
