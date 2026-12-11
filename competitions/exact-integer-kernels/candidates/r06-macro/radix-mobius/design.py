"""Generate only analytic data and bind the actual closed diagnostic C11 TU."""

from decimal import Decimal, localcontext
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
HDR = ROOT / ".runtime/eik-r01/eik.h"
REF = ROOT / ".runtime/eik-r01/template.c"
HDR_HASH = "a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"
REF_HASH = "3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df"
FN = ("sigmoid", "tanh", "exp")
M, U = 1 << 23, 1 << 32


def digest(data):
    return sha256(data).hexdigest()


def save(path, o):
    path.write_bytes((json.dumps(o, indent=2) + "\n").encode("ascii"))


def logs():
    with localcontext() as c:
        c.prec = 68
        a = Decimal(2).ln()
        l, h = F(a.next_minus()), F(a.next_plus())
    cuts, multiples = [0], [0]
    for n in range(1, 24):
        a, b = (j * (2*n-1) * (1 << 27) for j in (l, h))
        k = a // 1
        assert k < a < b < k + 1
        cuts.append(k)
        a, b = (j * n * (1 << 31) for j in (l, h))
        k = round((a+b)/2)
        assert k - F(1,2) < a < b < k + F(1,2)
        multiples.append(k % U)
    assert cuts[-1] < U - 1 and 47*l*(1 << 27) > U
    cuts += [U-1] * (32-len(cuts))
    return cuts, multiples


def reciprocals():
    # d normalized to [2^31, 2^32), with cells of width 2^23.
    return [round(F(1 << 62, (j << 23) + (1 << 22))) for j in range(256, 512)]


def verify_bounds():
    a = F(7,20)
    assert F(1385) < 1680 - 840*a - 20*a**3
    vmax = a*a*(1 << 31)
    for x in (vmax, a*(1 << 31), 5*a**3*(1 << 30),
              2*(1680+180*a*a+a**4)*(1 << 20)):
        assert x < U
    ec = 2 + F(2*180,2048) + 4*a*a/2048
    eo = 2 + (1+a)*5/256
    center = (840+360*a+60*a*a+4*a**3) / 4096
    assert ec + eo + center < F(9,2)
    eta = F(9,2)/(1385*(1<<20))
    pade = 3*a**9/(1385*15120)
    eps = F(63,10**10)
    assert (1+eta)*(1+pade)/(1-eta)-1 < eps
    assert (F(13,8))*(1-eps) > F(8,5)  # true exp(0.5) > 13/8
    nlo = 1384*(1<<20)
    qshift = F(1,nlo)
    both = (1+F(8,3*nlo))*(1+qshift)-1
    err1 = (1+eps/(1-eps))*(1+qshift)-1
    errt = (1+2*eps/(1-eps))*(1+both)-1
    assert (1<<31)*err1/(1-err1)+6 < 24
    assert (1<<31)*errt/(1-errt)+6 < 40

    re0 = F(1,512)+F(1,1<<31)
    er1 = (1<<31)*re0**2+4
    er2 = (1<<31)*(er1/(1<<30))**2+4
    assert er1 < 8197 and er2 < 5
    # Quantized Newton subtractors are positive and fits uint32; each
    # multiply-high by the correction drops <4 reciprocal ticks.
    assert ((1<<31)*(1+re0))/(1<<30)<4
    return {
        "pade_pair_Q20_error_ticks": "9/2 (strict)",
        "reduced_exp_relative_error": "63/10000000000 (strict)",
        "newton1_max_reciprocal_integer_tick_error_upper_ceil": -((-er1)//1),
        "newton2_max_reciprocal_integer_tick_error_upper_ceil": -((-er2)//1),
        "absolute_Q30_mantissa_error_ticks_by_function": dict(zip(FN,(24,40,24))),
        "table_bytes": 4*(32+24+256),
    }


def data():
    l, a = logs()
    return (("mb_cut", l), ("mb_log", a), ("mb_recip", reciprocals()))


def generate():
    src = b""
    for name, vs in data():
        src += f"static const uint32_t {name}[{len(vs)}] = {{\n".encode("ascii")
        for p in range(0,len(vs),8):
            src += ("    "+", ".join(f"{x}u" for x in vs[p:p+8])+",\n").encode("ascii")
        src += b"};\n"
    src += b"\n" + (HERE/"kernel.c").read_bytes() + b"\n"
    wrapper = b"uint32_t mb_probe(uint32_t w, uint32_t fn) { return mb_fast(w, fn); }\n"
    assert digest(HDR.read_bytes()) == HDR_HASH and digest(REF.read_bytes()) == REF_HASH
    old = REF.read_bytes()
    for i, f in enumerate(FN):
        pat = (f"static bool fast_{f}(uint32_t x, uint32_t *out)\n"
               "{\n    (void)x;\n    (void)out;\n    return false;\n}").encode("ascii")
        assert old.count(pat) == 1
        old = old.replace(pat, (f"static bool fast_{f}(uint32_t x, uint32_t *out)\n"
                                f"{{\n    uint32_t y = mb_fast(x, {i}u);\n"
                                "    if (!y) return false;\n    *out = y;\n    return true;\n}").encode("ascii"))
    return src+wrapper, src+old


def model(w, fn, tab):
    e = ((w>>23)&255)-125
    if not 0 <= e < 5: return 0, "scope"
    cut, xlog, rs = (v for _,v in tab)
    x = ((w&(M-1)) + M) << (e+3+(fn==1))
    n = sum(x > y for y in cut[1:])
    r = ((x<<3)-xlog[n]) % U
    if r>>31: r -= U
    a = abs(r)
    hi = lambda x,y: x*y//U
    v = 2*hi(a,a)
    c = (1680<<20) + 45*v//512 + hi(v,v)//1024
    o = 105*a//256 + 5*hi(v,a)//256
    if r<0: o = -o
    p,q = c+o,c-o
    k, neg = 127, w>>31
    if fn==2:
        u,d = (q,p) if neg else (p,q)
        k += -n if neg else n
    else:
        s = q >> n
        d = p+s
        u = p-s if fn==1 else q if neg else p
        if fn==0 and neg: k -= n
    assert 0 < u < 2*d and (1<<30)<d<U
    shifts=0
    while u<d:
        u *= 2; k -= 1; shifts += 1
    assert shifts<=3
    rem = u-d
    if d < 1<<31: d *= 2; rem *= 2
    t = rs[(d>>23)-256]
    for _ in range(2):
        t = 4*hi(t,(1<<31)-hi(d,t))
    y = (1<<30)+hi(rem,t)
    err = 40 if fn==1 else 24
    if not (1<<30)+err <= y < (1<<31)-err: return 0,"seam"
    if (y+64-err)%128 > 128-2*err: return 0,"rne"
    return ((k-1)<<23)+((y+64)>>7)+(neg<<31 if fn==1 else 0), "hit"


if __name__ == "__main__":
    probe, entry = generate()
    rep = {
        **verify_bounds(), "scope": "same analytic producer, projections and terminal quotient; 1/4 <= |x| < 8",
        "generated_probe_sha256": digest(probe), "generated_diagnostic_with_fixed_fallback_sha256": digest(entry),
        "fixed_reference_sha256": REF_HASH, "fixed_header_sha256": HDR_HASH,
        "probe_source_bytes": len(probe), "diagnostic_source_bytes": len(entry),
    }
    (HERE/"probe.c").write_bytes(probe)
    (HERE/"entry.c").write_bytes(entry)
    save(HERE/"design.json", rep)
    print(json.dumps(rep,indent=2))
