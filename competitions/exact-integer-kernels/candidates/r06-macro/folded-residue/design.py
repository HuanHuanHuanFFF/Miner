"""Exp rank with exact recovery of the residual product's high half."""

from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
MAG_LO,MAG_HI=0x3d000000,0x41000000
Q=1<<31
B=1<<16
MASK=B-1
ERR=Q//8
SCALE=1<<20
N=255


def sha(b):
    return sha256(b).hexdigest()


def save(n,obj):
    (HERE/n).write_bytes((json.dumps(obj,indent=2)+"\n").encode("ascii"))


def exp_bounds(x):
    with localcontext(prec=84):
        v=D(x.numerator)/D(x.denominator)
        assert F(v)==x
        y=v.exp()
        return F(y.next_minus()),F(y.next_plus())


def exponent(x):
    r=x.numerator.bit_length()-x.denominator.bit_length()
    return r-(x<F(2)**r)


def exact_floor(x):
    return x.numerator//x.denominator


def make_bank():
    rows=[]
    seams=[]
    for negative in (0,1):
        s=(-1 if negative else 1)
        for j in range(1,N+1):
            x,c,y=(F(2*j+k,64)*s for k in (0,1,2))
            lo,hi=min(x,y),max(x,y)
            e1=exponent(exp_bounds(lo)[0])
            e2=exponent(exp_bounds(hi)[1])
            if e1!=e2:
                rows.append([0,0,0])
                seams.append([negative,j])
                continue
            assert -126<e1<127
            a,b=(u*F(2)**(23-e1) for u in exp_bounds(c))
            assert round(a)==round(b)
            m=round(a)
            assert 1<<23<=m<1<<24
            # The +1/2 is built into the anchor before recovering the quotient.
            p,r=(exact_floor(256*(u*F(63,64)+F(1,2))) for u in (a,b))
            assert p==r
            rank=(e1+126)*(1<<23)+(p>>8)
            res=((m&(SCALE-1))%MASK)
            meta=res<<8|(p&255)
            assert 0<rank<1<<31 and meta<1<<24
            rows.append([rank,m,meta])
    assert len(rows)==2*N
    return rows,seams


def proof():
    # r is exact Q28, in [-2^22,2^22]; q2 and q3 model the terms in Q31.
    mag=1<<22
    sq_bound=1<<18
    assert 512*8191<1<<32
    assert (1<<17)*21845<1<<32
    assert MASK*MASK+2*MASK==(1<<32)-1
    # Floors of the two 13-bit operands of the cubic plus p>>9; the
    # constant 21845/65536 is below 1/3 by one in 3*65536.
    cb=F(2*mag+31*mag+511*sq_bound,3*(1<<28)) + F(1,96)+F(1<<17,96*(1<<16))+1
    assert cb<F(3,2)
    d=F(1,64)
    remainder=Q*d**4/(24*(1-d/5))
    bound=2+cb+remainder
    assert bound<9
    maximum_true_T=Q*(d+d/(1-d))
    assert maximum_true_T<Q/30
    max_t=exact_floor(maximum_true_T+9)
    max_n=(SCALE-1)*max_t+((1<<32)-1)
    max_h=max_n>>32
    assert max_h+2<1<<15
    assert 15*max_t<1<<32 and (1<<27)+SCALE<1<<32
    assert (2047<<20)+(255<<23)<1<<32
    assert 0<=2*B+3-2*MASK and 2*B+3+2*MASK<1<<32
    # A mantissa rounded to an integer, plus Q8 truncation of an independent
    # anchor. No binary32 value is taken from a previously rounded exp.
    exp_error=F(9,128)+maximum_true_T/(2*Q)+F(1,256)
    assert exp_error<F(ERR,Q)
    # Conventional split control: u < 2^20, t < max_t + 1.
    assert 15*MASK+(max_t>>16)*MASK<1<<32
    return {
        "input_R_max_abs":mag,"cube_error_Q31_bound":str(cb),
        "reduced_exp_tail_error_Q31_bound":str(bound),
        "absolute_rank_error_upper":str(exp_error),"guard_radius_Q31":ERR,
        "maximum_runtime_T":max_t,"maximum_inner_numerator":max_n,
        "maximum_numerator_upper_u32":max_h,"modulus":MASK,
        "bound_scope":"one binade, real orientation, Q31 quotient and positive residual product",
    }


def main():
    a,b=make_bank()
    save("design.json",{
        "scope":"central two-sign exp, one frozen grid and exact CRT or two-limb control",
        "magnitude_interval":[f"{MAG_LO:08x}",f"{MAG_HI:08x}"],
        "row_words":3,"rows":len(a),"rows_omitted_at_true_binade_seams":b,
        "table_bytes":len(a)*12,"bank":a,"proof":proof(),
        "driver_sha256":sha(Path(__file__).read_bytes()),
    })
    print("Rows:",len(a), "seams:",len(b),"table bytes:",len(a)*12)


if __name__=="__main__":
    main()
