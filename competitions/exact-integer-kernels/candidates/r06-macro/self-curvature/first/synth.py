"""Build one exp derivative table; all certificate bounds in integers/Fractions."""
from fractions import Fraction as F
from hashlib import sha256
import json
from math import ceil, factorial
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
BASE, SIGN, MASK = 0x3f800000, 1 << 31, (1 << 32)-1
M, N, S, B = 1 << 23, 16384, 1 << 17, 1 << 160
MODES = ("positive", "paired")


def digest(raw):
    return sha256(raw).hexdigest()


def sha(path):
    return digest((HERE/path).read_bytes())


def save(name, obj):
    (HERE/name).write_bytes((json.dumps(obj, indent=2)+"\n").encode("ascii"))


def bounds(key):
    # Natural ordered axis: positive, followed by complemented negatives.
    assert BASE <= key < BASE+2*M
    neg = key >= BASE+M
    w = key ^ (MASK if neg else 0)
    a = M+w%M
    # |x|/32 = a/2^28 < 1/16; each rounded-down term loses
    # <2 ticks and the positive tail loses less than one.
    assert 2*B < 16**33*factorial(33)
    lo = t = B
    for j in range(1, 33):
        t = (t*a)//(j << 28)
        lo += t
    hi = lo+65
    for _ in range(5):
        lo, hi = lo*lo//B, (hi*hi+B-1)//B
    return (F(B,hi), F(B,lo)) if neg else (F(lo,B), F(hi,B))


def unique(v):
    a,b = v
    assert a == b
    return a


def exponent(y):
    b = y.numerator.bit_length()-y.denominator.bit_length()
    return b-int(y < F(2)**b)


def row(i):
    start = BASE+i*N
    raw = (start ^ MASK)-(N-1) if i >= 512 else start
    left,right = bounds(start),bounds(start+N-1)
    ex = [unique(map(exponent, a)) for a in (left,right)]
    record = {"index": i, "base": f"{raw:08x}", "exponents": ex}
    if ex[0] != ex[1]:
        record["seam"] = True
        return (0,0,0), record
    e = ex[0]
    off = (126+e)*M
    scale = F(2)**(-e)
    center = [y*scale for y in bounds(start+N//2)]
    H = off+unique(int(y*M) for y in center)-N
    C0 = unique(round((off-H+y*M)*S) for y in center)+S//2+8192
    A = unique(round(y*S) for y in center)
    # Exact continuous rank = off + M * center * exp(t/M). All errors
    # in Q17 ticks.  The third derivative bound uses y/2^e < 2.
    m = N//2
    trunc = F(2*S*m**3, 6*M*M)
    linear = max(abs(A-S*y) for y in center)*m
    curve = max(abs((A >> 7)-S*y/128) for y in center)*m*m/(1 << 17)
    err = F(1,2)+linear+curve+F(m,1024)+1+trunc
    assert err < 8192
    def ideal(y):
        return (off-H+y*scale*M)*S+S//2+8192
    low = int(ideal(left[0])-err)
    high = ceil(ideal(right[1])+err)
    products = [A*m, (A >> 7)*m, m*ceil(F((A >> 7)*m,128))]
    assert 0 < H < SIGN and 0 < C0 <= MASK and 0 < A < SIGN
    assert max(products) < SIGN and 0 < low <= high <= MASK
    record.update(seam=False, error_ticks_up=ceil(err),
                  abs_products=products, p_interval=[low,high])
    return (H,C0,A),record


def make():
    table,proof = zip(*(row(i) for i in range(1024)))
    raw = b"".join(struct.pack("<IIi", *r) for r in table)
    inc = ("static const struct jet table[1024] = {\n"+
           "".join("  {%du,%du,%d},\n"%r for r in table)+"};\n").encode("ascii")
    stats = {}
    for sign in range(2):
        group = proof[512*sign:512*(sign+1)]
        active = [r for r in group if not r["seam"]]
        stats[str(sign)] = {
            "active":len(active), "seam_base":[r["base"] for r in group if r["seam"]],
            "max_A":max(table[r["index"]][2] for r in active),
            "max_abs_products":list(map(max,zip(*(r["abs_products"] for r in active)))),
            "p_limits":[min(r["p_interval"][0] for r in active),max(r["p_interval"][1] for r in active)],
            "max_err_ticks_up":max(r["error_ticks_up"] for r in active)}
    return raw,inc,{"driver":sha("synth.py"),"plan":sha("PLAN.md"),
                    "bank":digest(raw),"source":digest(inc),"summary":stats,"rows":list(proof)}


if __name__ == "__main__":
    raw,inc,doc = make()
    (HERE/"bank.bin").write_bytes(raw)
    (HERE/"bank.inc").write_bytes(inc)
    save("design.json", doc)
    print(doc["summary"])
