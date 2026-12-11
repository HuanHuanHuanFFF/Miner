"""Complete oracle-pair polarity test (not a target division or candidate ABI)."""
from collections import Counter
from fractions import Fraction as F
import json
from math import floor,ceil
from time import perf_counter

from common import HERE,t,SHA,LO,N,L,FNS,ORACLE_BASE,FB,P2
from common import hx,z,ex,rr,expbox,decode,ds,outputs,br,odM,dump

Q=1<<144
MUNIT=1<<32
RUNIT=1<<64


def up(a,b):
    return -(-a//b)


def box(x):
    l,h=expbox(x)
    return floor(l*Q),ceil(h*Q)


def sign(a):
    return (a>0)-(a<0)


def bound_sign(x,y):
    s=sign(x)
    return s if sign(y)==s else 0


def exact_output_boxes(e,u,v):
    if e=="D":
        return ((Q,Q+v),(Q,Q+u))
    if e=="S":
        return ((u,Q+u),(v,Q+v))
    return ((u-Q,Q+u),(v-Q,Q+v))


def rank_around(f,e,ab):
    d=1<<(23-e)
    (a,b),(c,k)=exact_output_boxes(f,*ab)
    lo=a*d//b
    ans=(2*a*d+b)//(2*b)
    assert lo==c*d//k and ans==(2*c*d+k)//(2*k) and L<=lo<2*L and L<=ans<2*L
    c0=(126+e)<<23
    return c0+lo,c0+ans,lo,ans


def census(s,get=box, keep_examples=True):
    start=s["rows"][(ORACLE_BASE-LO)//N]
    assert start["base_zword"]==hx(ORACLE_BASE)
    h=P2(ex(ORACLE_BASE)-23)
    td=int(2/h)
    Araw,Sraw=start["packed_A_then_S"]
    HA=1<<(FB-((Araw>>FB)-12))
    Aq,eq=decode(Araw)
    Sq,_=decode(Sraw)
    a=Aq*HA
    assert a.denominator==1 and eq==F(1,2*HA)
    a=int(a)
    a0=Aq*RUNIT
    s0=Sq*RUNIT*h
    assert a0.denominator==s0.denominator==1
    a0,s0=int(a0),int(s0)
    co_lo,co_hi=get(z(ORACLE_BASE+N//2))
    cen0,cen1=Q*Q//(Q+co_hi),up(Q*Q,Q+co_lo)
    E_lo,E_hi=get(z(ORACLE_BASE))
    st0,st1=get(h)
    outs={f:Counter() for f in FNS}
    seen={}
    qfactor=3*td*td
    nbit={f:0 for f in FNS}
    eys={f:v["e_y_if_clean"] for f,v in start["geometry_by_output"].items()}
    assert eys=={"D":-8,"S":-1,"T":-1}
    for j in range(N):
        zraw=ORACLE_BASE+j
        r=j-N//2
        ab=abs(r)
        d0=a0-s0*r
        for f,e in eys.items():
            lo,correct,k,ans=rank_around(f,e,(E_lo,E_hi))
            assert lo+1<((e+128)<<23)
            c=outs[f]
            linear=(d0 if f=="D" else RUNIT-d0 if f=="S" else RUNIT-2*d0)
            n=linear*(1<<(23-e))//RUNIT
            c["raw_affine_pair_actually_contains_RNE"]+=n<=ans<=n+1
            out_M=(2*k+1)*(MUNIT>>(24-e))
            m=out_M if f=="D" else MUNIT-out_M if f=="S" else (MUNIT-out_M)//2
            want=1 if ((correct==lo+1)==(f=="D")) else -1
            D=(MUNIT-2*m)
            C=a*D+m*HA
            H0=(a*MUNIT-m*HA)*td-C*r
            b=(MUNIT*td+ab*D)*qfactor+(2*C+D)*ab**3
            sgn=sign(H0)
            safe=2*qfactor*abs(H0)>b
            assert not safe or sgn==want
            # Exact b_l (no truncation) but actual quantized D0, with the
            # original exp factors left separate; independent quantization check.
            u=a*(MUNIT-m)*co_lo-(HA-a)*m*E_hi
            v=a*(MUNIT-m)*co_hi-(HA-a)*m*E_lo
            qa=bound_sign(u,v)
            # Exact D0, but remove exp(b_l) by using only t=r/2.
            c1=MUNIT*td-D*r
            c2=m*(td+r)*Q
            p=bound_sign(cen0*c1-c2,cen1*c1-c2)
            c["words"]+=1
            c["quantized_anchor_linear_half_angle_uncertified"]+=not safe
            c["quantized_anchor_linear_half_angle_wrong_without_guard"]+=sgn==-want
            c["quantized_anchor_linear_half_angle_exact_predicted_tie"]+=sgn==0
            c["quantization_alone_wrong_even_given_true_low_factor"]+=qa==-want
            c["quantization_alone_indeterminate_sign"]+=qa==0
            c["half_angle_linear_wrong_with_true_anchor"]+=p==-want
            c["half_angle_linear_true_anchor_indeterminate_sign"]+=p==0
            if H0:
                u=abs(H0)
                nbit[f]=max(nbit[f],(u//(u&-u)).bit_length())
            for t0,bad in (("cubic_alone",p==-want),("quantization_alone",qa==-want),
                           ("low32_alias",safe and sign(((H0+(1<<31))&0xffffffff)-(1<<31))==-want)):
                if keep_examples and bad and (f,t0) not in seen:
                    seen[f,t0]={"zword":hx(zraw),"function_input":hx(rr(zraw,f)),"lo_word":hx(lo),
                                "correct":hx(correct),"ideal_cayley_sign_linear_t":p,"ideal_low_factor_exact":qa,
                                "wanted_D_sign":want,"quantized_anchor_linear_cayley_num":H0,"raw_signed_offset":r}
        E_lo,E_hi=E_lo*st0//Q,up(E_hi*st1,Q)
    assert all((f,"cubic_alone") in seen or not keep_examples for f in FNS)
    return {f:dict(i) for f,i in outs.items()},nbit,seen


def main():
    st=t.stamp();t0=perf_counter()
    b=(HERE/"screen.json").read_bytes()
    s=json.loads(b)
    t0x=(HERE/"states.u32le").read_bytes()
    assert SHA(t0x)==s["layout"]["table_sha256"]
    stats,bits,examples=census(s)
    out={"start":st,"end":t.stamp(),"wall_seconds":perf_counter()-t0,"source_sha256":SHA((HERE/"census.py").read_bytes()),
         "screen_sha256":SHA(b),"oracle_common_raw_row":list(map(hx,(ORACLE_BASE,ORACLE_BASE+N))),
         "counts":stats,"max_abs_determinant_numerator_bits_after_removing_common_power_of_two_per_sample":bits,
         "finite_examples":{f+":"+k:v for (f,k),v in examples.items()},
         "scope":"Oracle gives the actual two surrounding binary32 raw words to the polarity stage; "
                 "actual target candidate pair only examined by separate nominal raw affine test. "
                 "2^-144 outward integer E recurrence and arithmetic, no output quotient implementation "
                 "or ISA cost. Cube guard uses per-word exact rational radius, not free at runtime."}
    dump("census.json",out)
    print(stats,bits)
    print(out["finite_examples"])


if __name__=="__main__":
    main()
