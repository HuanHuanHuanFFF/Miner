"""One fixed table-free square composition on a whole centered exp period."""

from fractions import Fraction as F
from hashlib import sha256
import json
from math import factorial
from pathlib import Path

HERE = Path(__file__).resolve().parent
Q = 1 << 31
RAD = F(89, 256)
LO, SPAN = 0x3d000000, 0x04000000
INV, LOG = 5909, 1488522236
ERR = 15


def sha(b):
    return sha256(b).hexdigest()


def save(name, obj):
    (HERE/name).write_bytes((json.dumps(obj,indent=2)+"\n").encode("ascii"))


def ln2_interval():
    # atanh(1/3), exact positive series and a geometric upper tail.
    s = 2*sum((F(1,(2*j+1)*3**(2*j+1)) for j in range(48)), F(0))
    t = F(2,97*3**97)*F(9,8)
    return s,s+t


def coeffs():
    a = RAD
    c7, c8 = F(1,5040), F(1,40320)
    p1 = 1+F(7,64)*a**6*c7
    p3 = F(1,6)-F(7,8)*a**4*c7
    p5 = F(1,120)+F(7,4)*a**2*c7
    k = p5/(2*p3)
    leading = k*(F(1,720)+2*a*a*c8)/(1+2*a*a*k)
    f = c8-leading
    p0 = 1-f*a**8/128
    p2 = F(1,2)+f*a**6/4
    p4 = F(1,24)-f*5*a**4/4
    p6 = F(1,720)+f*2*a*a
    b,c = p6/(2*leading),p5/(2*leading)
    u,v = b/c,1/c
    j,h = p4-leading*b*b,leading*c*c-F(1,2)
    assert (1+2*a*a*k)*leading == k*(F(1,720)+2*a*a*c8)
    assert 2*leading*b*c==p3
    # Test symbolic coefficient equality independently of the closed form.
    w=[0,F(1),u,0,v]
    ss=[sum(w[k]*w[i-k] for k in range(5) if 0<=i-k<5) for i in range(9)]
    p=[(h+F(1,2))*s for s in ss]
    p[0],p[1],p[2],p[4]=p0,p1,p[2]+p2-(h+F(1,2)),p[4]+j
    assert p==[p0,p1,p2,p3,p4,p5,p6,0,leading]
    return u,v,j,h,p0,p1,p2,leading


def prove():
    a=RAD
    u,v,j,h,p0,p1,p2,leading=coeffs()
    oq={name:round(Q*z) for name,z in zip("UVJHL",(u,v,j,h,p1-1),strict=True)}
    assert all(0<k<1<<30 for k in oq.values())
    guard = ERR
    lnlo,lnhi=ln2_interval()
    h0=F(INV,4096)
    assert h0<1/lnhi and 8*h0+F(1,2)<13
    m0=8*(1/lnlo-h0)+F(1,65536)/lnlo
    assert (F(1,2)+m0)*lnhi<a
    lnerr=12*max(abs(Q*s-LOG) for s in (lnlo,lnhi))
    assert lnerr < F(11,10)
    assert (F(1,2)+m0)*lnhi+lnerr/Q<a
    assert (1<<19)*INV+(1<<27)<1<<32
    # Bounding exp(a) avoids using host floating point in the certificate.
    big=sum(a**i/F(factorial(i)) for i in range(9)) + a**9/F(factorial(9))/(1-a/10)
    assert big<F(3,2)

    # Splitting each operand at bit 15: carry-free cross sum and <1.5
    # discarded ticks including low×low and the final halving.
    sqerr=F(3,2)
    assert 2*32767**2<1<<31 and 3*32767**2<1<<32
    coef=lambda c, m: sqerr+m*abs(c*Q-round(c*Q))
    s2=a*a
    s4=s2*s2
    e2=sqerr
    e4=sqerr+2*s2*e2
    wmax=a+u*s2+v*s4
    # Actual generated coefficient terms are floored. Even with their
    # quantized coefficients, the two nonnegative corrections are <= |r|.
    uh,vh=F(oq["U"],Q),F(oq["V"],Q)
    assert uh*a+vh*a**3<1
    whmax=a+uh*s2+vh*s4
    assert whmax<F(1,2)
    ew=coef(u,s2)+coef(v,s4)+u*e2+v*e4
    e_sq=sqerr+(2*wmax+ew/Q)*ew
    e_diff=coef(h,whmax*whmax+s2)+h*(e_sq+e2)
    assert oq["L"]==82 and 82*((Q//2-1)>>5)<1<<32
    e_lin=1+a*abs((p1-1)*Q-82)+F(82*31,Q)
    # Drop T7 and T8 Chebyshev terms and bound Taylor orders 9+.
    f=F(1,40320)-leading
    es=(a**7/(64*5040)+abs(f)*a**8/128+a**9/F(factorial(9))/(1-a/10))*Q
    errors={
        "real_chebyshev_and_series":es,
        "square_then_half":(e_sq+1)/2,
        "fourth_power_term":coef(j,s4)+j*e4,
        "square_difference_term":e_diff,
        "linear_coefficient_delta":e_lin,
        "omitted_constant_and_quadratic":Q*(abs(p0-1)+abs(p2-F(1,2))*s2),
        "ln2_reduction":F(3,2)*lnerr,
    }
    assert sum(errors.values())<guard and 2*guard<64
    assert F(2,3)*Q-guard>1<<30 and F(3,2)*Q+guard+128<1<<32
    return {"radius":str(a),"fixed_q31_constants":oq,"maximum_n":12,
            "uniform_error_q31_strict_less_than":guard,"error_q31_terms":{k:float(v) for k,v in errors.items()},
            "sum_of_certified_error_q31_terms":float(sum(errors.values())),
            "analytic_bound_in_worst_normal_binade_ULP":float(es/128),
            "ln2_constant_error_bound_q31":float(lnerr),"approximate_quotient_abs_error_bound":float(m0),
            "frozen_design_sha256":sha(Path(__file__).read_bytes())}


if __name__=="__main__":
    q=prove()
    save("design.json",q)
    print(q["fixed_q31_constants"],q["sum_of_certified_error_q31_terms"])
