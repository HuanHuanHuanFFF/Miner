"""Freeze adjacent shared knots and bound a centered jet of the secant weight."""

from decimal import Decimal, localcontext
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
import json
from math import ceil
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
LO, HI = 0x3d000000, 0x41000000
Q = 1 << 27
U = 1 << 25
N = 1 << 23
GUARD = 4
SIGN = 1 << 31
POW = lambda k: F(2)**k


def sha(data):
    return sha256(data).hexdigest()


def save(name, obj):
    (HERE/name).write_bytes((json.dumps(obj, indent=2)+"\n").encode("ascii"))


def expo(v):
    b = v.numerator.bit_length()-v.denominator.bit_length()
    return b-int(v<POW(b))


def rawval(w):
    assert 0 < w>>23 < 255
    return ((w&0x7fffff)+(1<<23))*POW((w>>23)-150)


@lru_cache(maxsize=None)
def box(x):
    if x == 0:
        return F(1),F(1)
    with localcontext(prec=86):
        v = Decimal(x.numerator)/Decimal(x.denominator)
        assert F(v) == x
        y = v.exp()
        return F(y.next_minus()),F(y.next_plus())


def tbox(x):
    a,b = box(x)
    return (a-1)/(a+1),(b-1)/(b+1)


def dbox(x):
    a,b = box(x)
    return 1/(1+b),1/(1+a)


def pack(a,b):
    e = expo(a)
    assert -16 <= e <= 15 and expo(b)==e
    m,n = (round(x*POW(27-e)) for x in (a,b))
    assert m==n and Q<=m<2*Q
    return ((e+16)<<27)+(m-Q)


def exp_bound():
    b = F(1,64)
    # For even power 2k, divide by factorial and use
    # 0 <= v**k-1-k*(v-1) <= k-1 for 0 <= v=u*u <= 1.
    even = b**4/(24*(1-b*b/10))
    # The odd powers 1 and 3 cancel. Bound the two remaining tails.
    odd = b**5/(120*(1-b*b/42)) + b**5/(36*(1-b*b/20))
    geo = 2*Q*(even+odd)
    # h is the signed nearest Q16 u. a approximates 2**17*(1-u*u).
    da = F(3)
    # Actual coefficient for rounded partial product q*j (q=a>>6, j=h>>5).
    dq = (67+(1<<17)*(F(1,2048)+F(1,1<<17)))/192
    dc = (1<<22)*abs(F(683,1<<22)-F(1,6144))
    dw = da+dq+dc+1
    # |P-Q25*t| not needed. For positivity of P, use a <= (r+32)/16
    # and signed correction d <= a/128. At r=0 both subtractions are zero.
    assert F(129,128)*F(33,16)<4
    assert F(2048*683,64*(1<<22))<F(1,128)
    assert (1<<22)*683<1<<32
    # Tight signed multiply bound: 2^22*(|u|(1-u^2) + snap and floor)
    # < 2^22*(1/2 + 1/1024) since |u|(1-u^2) <= 2/(3sqrt(3)) < 1/2.
    assert F(4,27)<F(1,4)
    assert (1<<22)*(F(1,2)+F(1,1024))*683<1<<31
    dm = 2*Q//32+1     # (right-left) < h*right, plus <=1 knot tick.
    assert dm == 8388609
    err = geo + F(dm)*dw/U + F(1,2) + 1
    assert err < GUARD
    assert ((1<<10)*4095*2+8191*8191+(8191*4095>>12)) < 1<<32
    return {"geometric_Q27":str(geo), "warp_Q25":str(dw),
            "maximum_certified_error_Q27":str(err), "error_Q27_display":float(err),
            "guard_Q27":GUARD}


def activation_geometry():
    # It is a property of the analytic blend, not an emitted activation.
    # We use Tbar = (T(a)+T(b))/2, from either chart's two exact knots.
    b=F(1,128)
    maxima = {p:(F(0),0) for p in ("sigmoid-","sigmoid+","tanh")}
    seams = dict.fromkeys(maxima,0)
    for j in range(2,512):
        l,r = tbox(F(j,64)),tbox(F(j+1,64))
        dt=(1-l[0]**2)/2
        # |Tbar - T(center)| <= sup |T''| b*b/2.
        dd=r[1]*dt*b*b/2
        for p in maxima:
            scale=1 if p=="tanh" else F(1,2)
            m=scale*dt # sup |f'|; also bounds |f'''|.
            curv=2*r[1]*m # bounds |f''''|.
            # Taylor remainder minus its secant; secant != derivative.
            # Ratios are eta=-T, nu=(3*T*T-1)/2, with derivatives 1 and <=3.
            err=(curv*b**4/12 + r[1]*m*b**4/12 + dd*m*b*b/2
                 + m*b**5/36 + 3*dd*m*b**3/6)
            a,c = ((1-r[1])/2,(1-l[0])/2) if p=="sigmoid-" else (
                ((1+l[0])/2,(1+r[1])/2) if p=="sigmoid+" else (l[0],r[1]))
            e = expo(a)
            seams[p] += (e!=expo(c))
            z = err*POW(23-e)
            if z > maxima[p][0]:
                maxima[p]=(z,j)
    assert all(v<F(1,16) for v,j in maxima.values())
    def outward(v):
        scale=10**9
        u=ceil(v*scale)
        s=f"{u//scale}.{u%scale:09d}"
        assert F(s)>=v
        return s
    return {"geometry_only_max_ULP":{p:{"upper_decimal_outward":outward(v),"row":j}
                                    for p,(v,j) in maxima.items()},
            "possible_output_binade_seam_rows":seams,
            "not_charged":"knot quantization, mixed-chart shifts, fixed-point warp, RNE, decline or fallback"}


def main():
    ex = [pack(*box(F(j,32))) for j in range(-256,257)]
    act = [pack(*tbox(F(j,64))) for j in range(2,65)]
    act += [pack(*dbox(F(j,64))) for j in range(64,513)]
    assert len(ex)==513 and len(act)==512
    # Include both copies of the chart boundary at z=1.
    tab=struct.pack("<1025I",*ex,*act)
    (HERE/"knots.u32le").write_bytes(tab)
    seam = [j for j in range(512) if (ex[j]^ex[j+1])>>27]
    assert len(seam)==23
    d={"exp_knots":len(ex),"activation_knots":len(act),"all_knot_bytes":len(tab),
       "exp_seam_indices":seam,"exp_bound":exp_bound(),"activation":activation_geometry(),
       "binary_sha256":sha(tab),"generator_sha256":sha(Path(__file__).read_bytes())}
    save("design.json",d)
    print("knots",len(tab),"exp seams",len(seam),"radius",d["exp_bound"]["error_Q27_display"])
    print("activation geometry only:",d["activation"])


if __name__=="__main__":
    main()
