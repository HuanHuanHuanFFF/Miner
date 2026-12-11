"""One O(1) lookahead per block, plus one shared analytic residual formula."""
from bisect import bisect_right
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"inverse-atlas"))
from build_atlas import Source

LO,HI=0x3d000000,0x41800000
Q=1<<31
MASK=(1<<32)-1
C=1488522236
REC=47274
E=64
ENTRIES=("blk_exp","blk_ideal")


def ceil(q):
    return -((-q)//1)


@lru_cache(None)
def log_box(x):
    if x==1:
        return F(0),F(0)
    with localcontext() as c:
        c.prec=112
        v=D(x.numerator)/D(x.denominator)
        assert F(v)==x
        z=v.ln()
        return F(z.next_minus()),F(z.next_plus())


def factor(k,b,p):
    w=F(1)
    for j in range(b):
        if (p>>(b-1-j))&1:
            w*=1+F(1,1<<(j+k))
    return w


def stable(f,l,h):
    a,b=f(l),f(h)
    assert a==b,(a,b,l,h)
    return a


def data():
    lo,hi=log_box(F(2))
    assert stable(ceil,lo*Q,hi*Q)==C and 0<24*(C-Q*lo)<3
    assert stable(lambda x:x//1,F(1<<15)/hi,F(1<<15)/lo)==REC
    assert F(1,4096)/lo+F(16,1<<15)<1
    tbl={}
    checks={}
    rim=C-4
    for k,b in ((1,2),(3,4),(7,8)):
        end=k+b-1
        scale=1<<(31-end)
        maxp=(1<<b)-1
        t,records=[],[]
        hi_lambda=log_box(F(1)+F(1,1<<k))[1]
        assert rim < 2*Q*log_box(F(1)+F(1,1<<k))[0]
        for p in range(maxp+1):
            gp=factor(k,b,p)
            l,h=log_box(gp)
            if k!=7:
                tick=stable(ceil,l*Q,h*Q)
            else:
                # Top 14 bits encode log defect in ticks of 8 relative to
                # p*Delta. Bottom 18 bits encode a directed affine bias.
                d=stable(lambda v:v//1,(p*scale-h*Q)/8,(p*scale-l*Q)/8)
                s=F(p,1<<end)
                h0=stable(ceil,((1+s)*l+1-gp)*Q,((1+s)*h+1-gp)*Q)
                assert 0<=d<1<<14 and 0<=h0<1<<18
                records.append((d<<18)|h0)
                tick=p*scale-8*d
            assert tick <= p*scale and tick > (p-1)*scale
            assert not p or tick>t[-1]
            t.append(tick)
        # Test every switch point and both sides, plus the dyadic index gaps.
        legal=set([0,rim])
        for p,c in enumerate(t):
            for pivot in (c,p*scale):
                legal.update(x for x in (pivot-1,pivot,pivot+1) if 0<=x<=rim)
        for r in legal:
            q=r//scale
            assert 0<=q<=maxp
            picked=q+int(q<maxp and r>=t[q+1])
            assert picked==bisect_right(t,r)-1
            if k==7:
                rec=records[q+1] if q<maxp else 0
                assert picked==q+int((r%scale)+8*(rec>>18)>=scale)
        max_remaining=max(min(rim,up-1)-dn for dn,up in zip(t,t[1:]+[MASK]) if dn<=rim)
        assert max_remaining >= 0
        if k!=7:
            tbl[f"log{k}"]=t+[MASK]
            assert max_remaining < Q*log_box(F(1)+F(1,1<<end))[0]
            rim=max_remaining
        else:
            tbl["bias"]=records+[0]
            assert max_remaining<scale+8
        checks[f"{k}/{b}"]={"delta_Q31":scale,"last_log_Q31":t[-1],
            "max_remaining_integer_ticks":max_remaining,"boundary_checks":len(legal)}
    tbl["prod12"]=[]
    for p in range(64):
        z=factor(1,6,p)*(1<<21)
        assert z.denominator==1 and 1<<21<=z<1<<23
        tbl["prod12"].append(int(z))
    assert rim<1<<25 and 255*(rim>>1)<1<<32
    # Generous constant independent of scored inputs. After reduction and two
    # directed thresholds, the true residual differs by <5 Q31 ticks.
    s=F(1,64)
    t=F(1,1<<14)+F(13,Q)
    delta=F(1,1<<14)+F(8,Q)
    def tail(x):
        return x*x/(2*(1-x/3))
    w=delta*Q*tail(s)+(5+Q*tail(t))/(1-s)+2+F(1,64)
    assert 2*w+2+F(1,32)<E
    eta_hi=(s+F(5,Q))/(1-s-F(5,Q))
    assert eta_hi*Q < 1<<26
    checks["analytic_error_Q31_ceiling"]=str(2*w+2+F(1,32))
    return tbl,checks


def range_and_entry(ideal):
    name="blk_ideal" if ideal else "blk_exp"
    p=Source(name,["w","given"] if ideal else ["w"],internal=False)
    f=p.op
    mag=f("and","w",0x7fffffff)
    p.guard(f("uge",f("sub",mag,LO),HI-LO),0)
    e=f("lshr",mag,23)
    m=f("or",f("and",mag,0x7fffff),0x800000)
    x=f("shl",m,f("sub",e,122))
    n=f("lshr",f("mul",f("lshr",x,16),REC),27)
    s=f("lshr","w",31)
    sm=f("sub",0,s)
    n=f("xor",n,sm)
    xq=f("add",f("xor",f("shl",x,3),sm),s)
    r=f("sub",f("sub",xq,f("mul",n,C)),f("mul",s,3))
    p.guard(f("uge",r,C-3),1)
    if ideal:
        y="given"
    else:
        d=[]
        for k,b in ((1,2),(3,4)):
            q=f("lshr",r,31-(k+b-1))
            h=p.load(f"log{k}",f("add",q,1),(1<<b)+1)
            take=f("uge",r,h)
            # Index from q in one addressing step, no search. The lookahead
            # high cut is already present when that side is selected.
            low=p.load(f"log{k}",q,(1<<b)+1)
            idx=f("add",q,p.pick(take,1,0))
            r=f("sub",r,p.pick(take,h,low))
            d.append(idx)
        q=f("lshr",r,17)
        z=p.load("bias",f("add",q,1),257)
        threshold=f("shl",f("lshr",z,18),3)
        carry=f("uge",f("add",threshold,f("and",r,131071)),131072)
        idx=f("add",q,p.pick(carry,1,0))
        z0=p.load("bias",q,257)
        cut=f("and",p.pick(carry,z,z0),262143)
        feedback=f("lshr",f("mul",idx,f("lshr",r,1)),13)
        v=f("sub",f("add",r,feedback),cut)
        pk=f("or",f("shl",d[0],4),d[1])
        a=p.load("prod12",pk,64)
        ah=f("lshr",a,6)
        al=f("and",a,63)
        bh=f("lshr",v,10)
        bl=f("and",v,1023)
        g=f("lshr",f("mul",ah,bh),5)
        cross=f("lshr",f("add",f("mul",ah,bl),f("shl",f("mul",al,bh),4)),15)
        y=f("add",f("shl",a,10),f("add",g,cross))
        phase=f("and",f("add",y,128),255)
        p.guard(f("uge",phase,257-E),2)
    result=f("add",f("lshr",y,8),f("and",f("lshr",y,7),1))
    bias=f("shl",f("add",n,126),23)
    return p.ret(f("add",bias,result))


def write():
    tbl,q=data()
    c=["/* Generated by emit.py. Unsigned C11 and analytic non-row tables. */",
       "/* Return statuses 0 outside, 1 reduction, 2 rounding (not values). */"]
    ir=[]
    for name,tab in tbl.items():
        n=len(tab)
        c += [f"static const uint32_t {name}[{n}] = {{"]
        c += ["    "+", ".join(str(v)+"u" for v in tab[i:i+8])+"," for i in range(0,n,8)]
        c += ["};",""]
        ir += [f"@{name} = internal unnamed_addr constant [{n} x i32] ["+
               ", ".join(f"i32 {x}" for x in tab)+"], align 4",""]
    for mode in (False,True):
        p=range_and_entry(mode)
        c+=p.c
        ir+=p.ir
    (HERE/"probe.c").write_text("\n".join(c),encoding="ascii",newline="\n")
    (HERE/"probe.ll").write_text("\n".join(ir),encoding="ascii",newline="\n")
    out={"table_bytes":4*sum(map(len,tbl.values())), "blocks":q,
         "fixed_RNE_error_Q31":E,"domain":"2^-5 <= |x| < 16","sentinels":[0,1,2]}
    (HERE/"math.json").write_text(json.dumps(out,indent=2)+"\n",encoding="ascii")
    return tbl,q


if __name__=="__main__":
    write()
