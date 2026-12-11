"""One pair of words per aligned interval. Enclosures independent of the dev grid."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from math import ceil, factorial, floor
from pathlib import Path
import json
import struct

HERE = Path(__file__).resolve().parent
M, N, S, BASE = 1<<23, 1<<14, 1<<31, 0x3f800000
U = 1<<160
FN = ("sigmoid","tanh")
PARAM = ((17,13,7,0x3df00000),(18,12,9,0x3f000000))


def digest(b):
    return sha256(b).hexdigest()


def sha(p):
    return digest((HERE/p).read_bytes())


def save(p,x):
    (HERE/p).write_bytes((json.dumps(x,indent=2)+"\n").encode())


@lru_cache(None)
def expbox(a):
    # exp(a/2^23), reduced to <1/8. Each term loses <2 units.
    assert 0 < a < 4*M and 2*U < 8**33*factorial(33)
    lo = v = U
    for k in range(1,33):
        v = (v*a)//(k<<28)
        lo += v
    hi = lo+65
    for _ in range(5):
        lo,hi = lo*lo//U,(hi*hi+U-1)//U
    return lo,hi


def fy(g,w):
    def project(z):
        if g==2:
            return F(z-U,z+U)
        return F(U if g else z,z+U)
    return sorted(project(z) for z in expbox((M+w%M) << (g==2)))


def power(y):
    k = y.numerator.bit_length()-y.denominator.bit_length()
    return k-int(F(2)**k>y)


def unique(seq):
    a,b = seq
    assert a==b
    return a


def row(g,j):
    f = int(g==2)
    q,k,r,prefix = PARAM[f]
    w = BASE+j*N+(g==1)*S
    idx = 1024+j if f else ((w^(w<<8))>>22)&1023
    assert f or idx == (((w+N-1)^((w+N-1)<<8))>>22)&1023
    lo,hi = fy(g,w),fy(g,w+N-1)
    ex = [unique(map(power,z)) for z in (lo,hi)]
    m,Q = N//2,1<<q
    record = {"chart":g,"w":f"{w:08x}","index":idx,"ex":ex}
    def drop(reason):
        record["reason"] = reason
        return (0,0),record
    if ex[0]!=ex[1]:
        return drop("seam")
    e = ex[0]
    scale = 1<<(-e)
    def rank(y):
        return ((126+e)+y*scale)*M
    # Normalized slope and half curvature, scaled to stored units.
    center = fy(g,w+m)
    def jet(y):
        if f:
            a = 1-y*y
            b = -2*y*a
        else:
            a = (1-2*g)*y*(1-y)
            b = y*(1-y)*(1-2*y)
        return a*scale*Q, b*scale*Q*(1<<k)/(2*M)
    # Directed interval arithmetic: evaluate derivative polynomials by sign.
    if f:
        lin,curv = [1,0,-1],[0,-2,0,2]
    else:
        lin,curv = [0,1-2*g,2*g-1],[0,1,-3,2]
    def bounds(p):
        return [sum(v*center[i if v>=0 else 1-i]**d for d,v in enumerate(p)) for i in (0,1)]
    slopes = [v*scale*Q for v in bounds(lin)]
    coeffs = [v*scale*Q*(1<<k)/(2*M) for v in bounds(curv)]
    for y in center:
        l,c = jet(y)
        assert slopes[0]<=l<=slopes[1] and coeffs[0]<=c<=coeffs[1]
    a = unique(floor(x+1) for x in slopes)
    b = unique(round(x) for x in coeffs)
    record.update(slope=a,curve=b)
    if not (-(1<<18)<=a<(1<<18) and -128<=b<128):
        return drop("field")
    period = 1<<(19-r)
    low = (a%524288)>>r
    top = unique(round((rank(y)-prefix-(1<<(31-q))-low)/period) for y in center)
    if not 0<=top<8192:
        return drop("prefix")
    H = (top<<19) | (a%524288)
    origin = prefix+(H>>r)
    # Center the quadratic mismatch over t^2 in [0,m^2].
    def intercept(y,c):
        return (rank(y)-origin)*Q+Q//2+16384+(c-b)*m*m/(2<<k)
    B = unique(256*round((intercept(y,c)-b%256)/256)+b%256 for y,c in zip(center,coeffs))
    # |sig'''| <= 1/4; |tanh'''| = |2(1-y^2)(3y^2-1)| <= 2.
    rem = (2 if f else F(1,4))*Q*scale*m**3/(6*M*M)
    slope = max(abs(a-s-v) for s in slopes for v in (0,1))*m
    quad = max(abs(b-c) for c in coeffs)*m*m/(2<<k)
    err = ceil(128+slope+quad+rem)
    mult = [abs(b)*m,(abs(a)+ceil(F(abs(b)*m,1<<k)))*m]
    def ideal(y):
        return (rank(y)-origin)*Q+Q//2+16384
    p_range = [int(ideal(min(lo+hi))//1)-err,ceil(ideal(max(lo+hi)))+err]
    record.update(err=err,abs_product=mult,p_range=p_range)
    if err>=16384:
        return drop("precision")
    if max(mult)>=S or min(B,p_range[0])<0 or max(B,p_range[1])>=2*S:
        return drop("width")
    record["reason"]="active"
    return (H,B),record


def make():
    table,records,stats = [None]*1536,[],{}
    for g in range(3):
        for j in range(512):
            pair,record = row(g,j)
            idx = record["index"]
            assert table[idx] is None
            table[idx] = pair
            records.append(record)
        rows = records[-512:]
        live = [v for v in rows if v["reason"]=="active"]
        stats[str(g)] = {"reasons":dict(Counter(v["reason"] for v in rows)),
                         "slope":[min(v["slope"] for v in live),max(v["slope"] for v in live)],
                         "curve":[min(v["curve"] for v in live),max(v["curve"] for v in live)],
                         "max_err":max(v["err"] for v in live),
                         "max_product":list(map(max,zip(*(v["abs_product"] for v in live)))),
                         "p_range":[min(v["p_range"][0] for v in live),max(v["p_range"][1] for v in live)]}
    blob = b"".join(struct.pack("<II",*r) for r in table)
    inc = ("static const struct cell bank[1536] = {\n"+
           "".join("  {%du,%du},\n"%r for r in table)+"};\n").encode("ascii")
    return blob,inc,{"script":sha("synth.py"),"plan":sha("PLAN.md"),"table":digest(blob),
                     "source":digest(inc),"bytes":len(blob),"stats":stats,"rows":records}


if __name__=="__main__":
    raw,src,doc = make()
    (HERE/"bank.bin").write_bytes(raw)
    (HERE/"bank.inc").write_bytes(src)
    save("design.json",doc)
    print(doc["stats"])
