"""A single analytic chart; exact-c and development traces are not read here."""
from decimal import Decimal, Inexact, localcontext
from fractions import Fraction as F
from functools import cache
import json
import math
import struct

from common import HERE, t, SHA, hx, N, K, Q, S, HI_A, E_UNIT, LO, HI, M, ROWS


@cache
def t_box(w):
    z = t.xrat(w)
    with localcontext(prec=68) as ctx:
        arg = Decimal(-2*z.numerator) / Decimal(z.denominator)
        assert F(arg) == -2*z and not ctx.flags[Inexact]
        v = arg.exp()  # Decimal.exp is correctly rounded with ROUND_HALF_EVEN
        l, h = F(v.next_minus()), F(v.next_plus())
    return (1-h)/(1+h), (1-l)/(1+l)


def chart_exponent(lo, hi):
    e = lo.numerator.bit_length()-lo.denominator.bit_length()
    e -= lo < F(2)**e
    return e if F(2)**e < lo <= hi < F(2)**(e+1) else None


def quant(lo, hi):
    a,b = round(lo),round(hi)
    assert a == b
    return a


def cubic(a,b):
    z = [a*a,b*b]
    if z[0] <= F(2,3) <= z[1]:
        z.append(F(2,3))
    return max(abs(-2+8*u-6*u*u) for u in z)


def row(w):
    mid = w+N//2
    l, r = t_box(w)[0],t_box(w+N)[1]
    eT, eD = chart_exponent(l,r), chart_exponent(1-r,1-l)
    if None in (eT,eD):
        return {"z_left":hx(w), "words":[0,0,0], "reason":"binade seam", "eT":eT, "eD":eD}
    assert max(eT,eD)==-1 and -5<=min(eT,eD)<=-2
    m = -min(eT,eD)
    H = 1<<(23+m)
    d = t.xrat(w+1)-t.xrat(w)
    assert t.xrat(w+N)-t.xrat(w)==N*d
    assert t.xrat(mid)-t.xrat(w)==N//2*d
    a,b = t_box(mid)
    h = N//2
    P0 = quant(a*H*Q,b*H*Q)
    A = quant((1-b*b)*H*d*Q,(1-a*a)*H*d*Q)
    C = quant(a*(1-b*b)*H*d*d*Q*S,b*(1-a*a)*H*d*d*Q*S)
    rem = cubic(l,r)*H*(h*d)**3/6
    # Clipped inner product is exact as a signed value, then floor. The
    # resulting truncation costs at most |t|/Q, not a general wide multiply.
    quant_err = F(1+h,2*Q) + F(h*h,2*Q*S) + F(h,Q)
    tick = (rem+quant_err)*Q
    err = tick//E_UNIT+1  # strict upper bound, even when tick is integral
    err_ticks = err*E_UNIT
    assert tick < err_ticks < Q/2 and 0<err<64
    assert 0<A<1<<23 and 0<=C<1<<15 and 0<=P0>>32<1<<17
    assert max((A>>HI_A)*h,C*h)<1<<31
    assert P0//Q > math.ceil(F((A>>HI_A)*h,Q>>HI_A))
    # |P - Q*g_f| before projection, then align g_f to the output step and
    # add RNE half-step and the enclosure radius. All lies in the same
    # centered lift interval even though P itself crosses many whole rings.
    coarse_bound = 2*Q+((1<<HI_A)-1)*h+h*math.ceil(F(C*h,S))
    max_step = Q<<m
    lifted_bound = coarse_bound + (max_step-Q) + max_step//2 + err_ticks
    assert lifted_bound < 1<<31
    words = [P0&(M-1), A|((m-2)<<23)|(int(eT<eD)<<25)|(err<<26),
             (P0>>32)|(C<<17)]
    assert all(0<=v<M for v in words)
    return {"z_left":hx(w), "words":words, "eT":eT, "eD":eD,
            "P0":P0,"A":A,"C":C,"error_strict_ticks":err_ticks,
            "taylor_bound_ticks_up":math.ceil(rem*Q),
            "quantization_bound_ticks_up":math.ceil(quant_err*Q),
            "coarse_linear_bound_ticks":coarse_bound,"centered_lift_bound_ticks":lifted_bound}


def data_c(planes):
    chunks = ["#include <stdint.h>", "", f"const uint32_t mrl_bank[3][{ROWS}] = {{"]
    for p in planes:
        chunks += ["    {"]
        chunks += ["        "+", ".join(f"0x{x:08x}u" for x in p[i:i+8])+","
                   for i in range(0,ROWS,8)]
        chunks += ["    },"]
    return "\n".join(chunks+["};",""])


def main():
    from emit import code
    start = t.stamp()
    data = [row(w) for w in range(LO,HI,N)]
    planes = list(zip(*(x["words"] for x in data)))
    c, ir, unguarded = code(planes)
    files = {"chart.c":data_c(planes), "probe.c":c, "probe.ll":ir, "unguarded.c":unguarded}
    files = {k:v.encode("ascii") for k,v in files.items()}
    for k,v in files.items():
        (HERE/k).write_bytes(v)
    active = [x for x in data if x["words"][1]]
    receipt = {"start":start,"end":t.stamp(),"seed":None,
               "magnitude_domain":[hx(LO),hx(HI)],"words_per_row":N,
               "k":K,"s":S.bit_length()-1,"slope_drop_for_proxy":HI_A,"guard_tick_unit":E_UNIT,
               "rows":ROWS,"active_rows":len(active),"bytes":ROWS*12,
               "row_packet_le_sha256":SHA(struct.pack(f"<{len(data)*3}I",*(v for p in planes for v in p))),
               "max_lift_bound_ticks":max(x["centered_lift_bound_ticks"] for x in active),
               "max_analytic_error_ticks":max(x["error_strict_ticks"] for x in active),
               "source_sha256":{f:SHA((HERE/f).read_bytes()) for f in ("common.py","synth.py","emit.py")},
               "generated_sha256":{k:SHA(v) for k,v in files.items()},"chart":data}
    (HERE/"chart.json").write_bytes((json.dumps(receipt,indent=2)+"\n").encode("ascii"))
    print({k:v for k,v in receipt.items() if k not in ("chart","source_sha256","generated_sha256")})


if __name__ == "__main__":
    main()
