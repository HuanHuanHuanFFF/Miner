"""Audit seam certificates and real rounded binade carries without Decimal.exp."""

from fractions import Fraction as F
from functools import lru_cache
import gzip
import json

from make import HERE, HI, LO, MASK, SIGN, W, sha


def p2(e):
    return F(2) ** e


def floor_log2(y):
    n = y.numerator.bit_length() - y.denominator.bit_length()
    return n - (y < p2(n))


def log_in_one_binade(y):
    assert 1 <= y <= 2
    u = (y-1)/(y+1)
    q = u*u
    t, lower = u, F(0)
    for i in range(40):
        lower += 2*t/(2*i+1)
        t *= q
    return lower, lower + 2*t/(81*(1-q))


LN2 = log_in_one_binade(F(2))


@lru_cache(maxsize=None)
def log_bounds(y):
    n = floor_log2(y)
    lo, hi = log_in_one_binade(y / p2(n))
    x, z = sorted(n*b for b in LN2)
    return lo+x, hi+z


def inv(f, y):
    if f == "exp":
        return log_bounds(y)
    if f == "tanh":
        assert 0 < y < 1
        return tuple(a/2 for a in log_bounds((1+y)/(1-y)))
    assert f == "sigmoid" and 0 < y < 1
    return log_bounds(y/(1-y))


def x_at(w, f):
    m = w & (SIGN-1)
    assert LO <= m < HI
    x = ((m & ((1<<23)-1)) | (1<<23)) * p2((m>>23)-150)
    return -x if w >> 31 and f != "tanh" else x


def strict_less(x, p):
    assert x < p[0], (x, p)


def strict_more(x, p):
    assert x > p[1], (x, p)


def in_output_binade(f, w, e):
    x = x_at(w, f)
    strict_more(x, inv(f, p2(e)))
    if f == "exp" or e < -1:
        strict_less(x, inv(f, p2(e+1)))


def main():
    layout = json.loads((HERE/"layout.json").read_bytes())
    receipt = json.loads((HERE/"receipt.json").read_bytes())
    packed = (HERE/"front-trace.jsonl.gz").read_bytes()
    assert sha(packed) == receipt["raw_sha256"] and layout["source_sha256"] == receipt["source_sha256"]
    seams, endpoints = [], 0
    for f, rows in layout["banks"].items():
        for row in rows:
            e, cut, w = row["start_e"], row["cut"], int(row["word0"],16)
            step = -1 if row["descending"] else 1
            tail = w + (W-1)*step
            in_output_binade(f, w, e)
            in_output_binade(f, tail, e + (cut != W))
            endpoints += 2
            if cut == W:
                continue
            lo, hi = w+(cut-1)*step, w+cut*step
            bound = inv(f, p2(e+1))
            strict_less(x_at(lo,f), bound)
            strict_more(x_at(hi,f), bound)
            seams.append([f, f"{lo:08x}", f"{hi:08x}", e+1])
    assert len(seams) == sum(layout["finite_monotone_boundary_assertions"].values())
    for w in (LO, HI-1):
        in_output_binade("sigmoid", w, -1)
        endpoints += 1
    carries, seen = [], set()
    host_checks, rv_out = 0, 0
    for line in gzip.decompress(packed).splitlines():
        t, f, wu, mu, yu, _ = json.loads(line)
        w, m, y = map(lambda h: int(h,16), (wu,mu,yu))
        if t != "rv32im":
            continue
        if not y:
            rv_out += 1
            continue
        host_checks += 1
        if m != 1<<24:
            continue
        assert (y & ((1<<23)-1)) == 0
        e = ((y>>23)&255)-127
        lower = inv(f, p2(e)-p2(e-25))
        strict_more(x_at(w,f), lower)
        if f=="exp" or e < 0:
            strict_less(x_at(w,f), inv(f, p2(e)))
        key = f, w
        assert key not in seen
        seen.add(key)
        carries.append([f, wu, yu])
    assert carries, "need a true-binade to RNE-binade carry in the native/target grid"
    r = {
        "status": "PASS",
        "audit": "40 positive rational log-series terms with geometric tail; no Decimal arithmetic or #50 output",
        "layout_sha256": sha((HERE/"layout.json").read_bytes()),
        "receipt_sha256": sha((HERE/"receipt.json").read_bytes()),
        "raw_trace_sha256": sha(packed),
        "raw_chart_endpoint_checks": endpoints,
        "first_true_word_at_new_binade_witnesses": seams,
        "covered_native_exact_c_calls_used_for_free_significand": host_checks,
        "outside_native_sentinel_checks": rv_out,
        "true_binade_to_next_rounded_binade_carry_witnesses": carries[:24],
        "carry_count": len(carries),
    }
    (HERE/"audit.json").write_bytes((json.dumps(r, indent=2)+"\n").encode("ascii"))
    print(f"audited {endpoints} endpoints, {len(seams)} seams, {len(carries)} real rounding carries")


if __name__ == "__main__":
    main()
