"""Payload-window capacity, independent of slope fitting, free varying prefixes."""
from fractions import Fraction as F
from math import factorial,floor
from synth import M,U,FN,PARAM,power,unique,sha,save


def rank(g,w):
    e = (w>>23)-127
    x = F(M+w%M,1<<(23-e))*(2 if g==2 else 1)
    assert 0 < x < 32 and 2*U < 8**33*factorial(33)
    lo = a = U
    for k in range(1,33):
        a = (a*x.numerator)//(x.denominator*256*k)
        lo += a
    hi = lo+65
    for _ in range(8):
        lo,hi = lo*lo//U,(hi*hi+U-1)//U
    def output(v):
        if g==2:
            return F(v-U,v+U)
        return F(U if g else v,v+U)
    vals = [output(v) for v in (lo,hi)]
    b = unique(map(power,vals))
    rs = [(126+b)*M+y*M*F(2)**(-b) for y in vals]
    r = unique(floor(v+F(1,2)) for v in rs)
    assert all(abs(v-r)<F(1,2) for v in rs)
    return r,b


def run():
    result = []
    for g in range(3):
        a,b = rank(g,122*M)
        z,c = rank(g,131*M-1)
        # dy/d(abs x) magnitude <= 1/4, y, 1 respectively; rank derivative
        # <= that bound times 2^(e-output exponent) between consecutive words.
        maximum = (2**(3-b)//4,16,2**(3-b))[g]
        spread = 1 << (32-PARAM[int(g==2)][0])
        distance = abs(z-a)
        # Adjacent exact ranks differ by <= maximum, rounded by <= maximum+1.
        # Union of R windows has at most R-1 gaps of <= maximum skipped ranks.
        n = (distance+1+maximum+spread+maximum-1)//(spread+maximum)
        result.append({"chart":g,"endpoints":[f"{a:08x}",f"{z:08x}"],"exponents":[b,c],
                       "speed_bound":maximum,"rank_distance":distance,"window":spread,
                       "min_windows":n,"min_bytes":8*n})
    return {"driver":sha("span.py"),"design":sha("synth.py"),"domain":"1/32 <= |x| < 16",
            "condition":"zero declines, fixed q per fn, 8 B per window. Sum assumes separate charts and shared tanh sign. Varying origins allowed.",
            "bounds":result,"sum_bytes":sum(x["min_bytes"] for x in result)}


if __name__=="__main__":
    doc = run()
    save("span.json",doc)
    print(doc)
