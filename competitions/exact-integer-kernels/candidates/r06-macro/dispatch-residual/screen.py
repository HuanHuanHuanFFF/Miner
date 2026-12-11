"""One lookup, unlimited address logic: upper bounds on accepted words.

Only the central signed binades are constrained. All arithmetic in the
certificates is integral, after outwardly enclosing the endpoints.
"""
from datetime import datetime
from decimal import Decimal, localcontext
from fractions import Fraction as R
from functools import cache
from hashlib import sha256
import json
from math import isqrt
from pathlib import Path
import platform

HERE = Path(__file__).resolve().parent
FN = ("exp", "sigmoid", "tanh")
N, SIGN, FULL = 1 << 23, 1 << 31, 1 << 32
LO, HI = 0x3d000000, 0x41800000
SLOTS, G = 1024, 16
Q = 1 << 128
METHODS = ("pairs_only", "strips_only", "full_32", "short", "one_gain")


def stamp():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def digest(raw):
    return sha256(raw).hexdigest()


def save(name, obj):
    (HERE/name).write_bytes((json.dumps(obj, indent=2, ensure_ascii=False)+"\n").encode())


def ilog(r):
    p = r.numerator.bit_length() - r.denominator.bit_length()
    return p - (r < R(2)**p)


@cache
def endpoint(f, w):
    e = (w >> 23 & 255)-127
    with localcontext() as c:
        c.prec = 92
        x = Decimal(N+w%N) * Decimal(2)**(e-23)
        assert R(x) == R(N+w%N, 1 << (23-e))
        E = (x*(2 if f == "tanh" else 1)).exp()
        l, h = R(E.next_minus()), R(E.next_plus())

    def output(v):
        if f == "exp":
            return 1/v if w & SIGN else v
        if f == "sigmoid":
            return 1/(1+v) if w & SIGN else v/(1+v)
        assert f == "tanh"
        return (v-1)/(v+1)

    a, b = sorted((output(l), output(h)))
    j = ilog(a)
    assert j == ilog(b) and -126 <= j <= 127
    ya, yb = [int(v*R(2)**(23-j)+R(1, 2))+(j+126)*N for v in (a, b)]
    assert ya == yb and a*R(2)**(23-j)+(j+126)*N > ya-R(1, 2)
    return a, b, j, ya + (w & SIGN if f == "tanh" else 0)


def k2(f, v):
    if f == "exp":
        return v
    if f == "sigmoid":
        return v*(1-v)*abs(1-2*v)
    return 2*v*(1-v*v)


def k1(f, v):
    return v if f == "exp" else (v*(1-v) if f == "sigmoid" else 1-v*v)


def pair_cap(n, k, g, slots=SLOTS):
    """For every gap, count compatible pairs over ALL labels together.

    Group gaps [d,2d-1] for a short integer certificate. On a line of
    fixed sign, the two adjacent residues give one 3-wide interval or
    two 2-wide intervals for the true increment, even modulo wrap.
    """
    if n == 1:
        return 1, 0
    pairs = 0
    d = 1
    while d < n:
        count = min(d, n-d)
        all_pairs = count*(2*(n-d)-count+1)//2
        bucket = count*g*(2+4*Q//(d*k))
        pairs += min(all_pairs, bucket)
        d *= 2
    # sum_i h_i^2 >= H^2 / slots;  H^2 - slots*H <= 2*slots*pairs.
    cap = (slots+isqrt(slots*slots+8*slots*pairs))//2
    return min(n, cap), pairs


def strip_cap(n, k, g, slots=SLOTS):
    """Signed-low-word wrap is linear on at most r intervals per key.

    r counts the affine strips for one address, including either endpoint.
    """
    r = 1 + (526*(n-1) + FULL-1)//FULL
    b = slots*r
    return min(n, 2*b+isqrt(16*g*b*Q//k)), r


def rotation_cap(n, k, rate, spread, g=G, m=SLOTS):
    """Any 32-bit gain; approximate its rotation by one small-gap pair.
    D and z are proof parameters, not circuit tuning knobs.
    """
    options = []
    for s in range(32):
        W = 1 << (32-s)
        # W is the output interval length, not the 32-bit numerator modulus.
        width = min(n, 1+W*Q//rate)
        D = max(1, min(W//2, isqrt(W*Q//spread)))
        z = max((n+D-1)//D, (D*n*spread+W*Q-1)//(W*Q), 1+isqrt(4*g*Q//(k*m)))
        # H <= m (6 + 4*n/W + n*T/W + z) + 4*g/(z*K).
        # The two floors must not be taken independently.
        a = m*(6+z) + (m*n*(4*Q+spread)*z*k + 4*g*Q*Q*W)//(W*Q*z*k)
        assert 1 <= D <= W//2 and z*D >= n and z*W*Q >= D*n*spread
        options.append(min(width, a))
    return options


def segment(f, start, stop):
    n = stop-start
    a, b, j, w0 = endpoint(f, start)
    c, d, h, w1 = endpoint(f, stop-1)
    assert j == h
    x, y = min(a, c), max(b, d)
    if f == "sigmoid":
        assert x > R(1, 2) or y < R(1, 2)
    e = (start >> 23 & 255)-127
    k = int(min(k2(f, x), k2(f, y))*R(2)**(2*e-23-j)*Q)
    v = sorted(k1(f,t)*R(2)**(e-j)*Q for t in (x,y))
    rate = int(v[0])
    spread = int(v[1])+1-rate
    assert 0 < rate and 0 < spread
    assert k > 0
    p, pairs = pair_cap(n, k, G)
    m, wraps = strip_cap(n, k, G)
    single = strip_cap(n, k, 1)[0]
    r = rotation_cap(n, k, rate, spread)
    need_g = (max(n-2*wraps*SLOTS,0)**2*k + 16*wraps*SLOTS*Q-1)//(16*wraps*SLOTS*Q)
    # Invert the increasing bound to get necessary labels at 16 gains.
    lo, hi = 0, n
    while hi-lo > 1:
        mid = (hi+lo)//2
        if strip_cap(n, k, G, mid)[0] == n:
            hi = mid
        else:
            lo = mid
    return {"first": f"{start:08x}", "last": f"{stop-1:08x}", "n": n, "out_exp": j,
            "rne": [f"{w:08x}" for w in (w0, w1)], "k_floor_q128": k,
            "pairs_ub": pairs, "wrap_pieces": wraps,
            "rate_floor_q128": rate, "spread_upper_q128": spread, "rotation_by_s": r,
            "short_required_g_if_1024": need_g, "short_required_slots_if_16_g": hi,
            "independent_caps": {"pairs_only": p, "strips_only": m, "one_gain": single}}


def row(f, base):
    parts = []
    a = base
    while a < base+N:
        j = endpoint(f, a)[2]
        l, r = a, base+N
        while r-l > 1:
            m = (r+l)//2
            if endpoint(f, m)[2] == j:
                l = m
            else:
                r = m
        parts.append(segment(f, a, r))
        a = r
    assert sum(r["n"] for r in parts) == N
    rate = min(p["rate_floor_q128"] for p in parts)
    totals = {}
    for method in METHODS:
        if method in ("pairs_only", "strips_only"):
            totals[method] = sum(p["independent_caps"][method] for p in parts)
            continue
        opts = []
        for s in range(32):
            # A seam can be strictly between two raw integers. Charge the
            # entire crossing gap for free instead of extending a derivative.
            width = len(parts)+(1 << (32-s))*Q//rate
            count = 0
            for p in parts:
                c = p["independent_caps"]
                bound = min(c["pairs_only"], p["rotation_by_s"][s])
                if method != "full_32":
                    bound = min(bound, c["one_gain" if method == "one_gain" else "strips_only"])
                count += bound
            opts.append(min(width, count))
        totals[method] = max(opts)
    return {"f": f, "base": f"{base:08x}", "parts": parts, "caps": totals}


def main():
    start = stamp()
    rows = [row(f, x+s) for f in FN for s in (0, SIGN) for x in range(LO, HI, N)]
    assert len(rows) == 54
    summary = {}
    for g in METHODS:
        byfn = {}
        for f in FN:
            v = [r["caps"][g] for r in rows if r["f"] == f]
            byfn[f] = [sum(t < N for t in v), sum(N-t for t in v)]
        summary[g] = byfn
        print(g, byfn, sum(a[1] for a in byfn.values()))
    all_parts = [p for r in rows for p in r["parts"]]
    print("smooth pieces", len(all_parts))
    for field in ("short_required_g_if_1024", "short_required_slots_if_16_g"):
        p = max(all_parts,key=lambda p:p[field])
        print(field,p[field],p["first"])
    print("exp bf800000", next(r["caps"] for r in rows if r["f"] == "exp" and r["base"] == "bf800000"))
    save("caps.json", {"started": start, "finished": stamp(), "python": platform.python_version(),
          "plan_sha256": digest((HERE/"PLAN.md").read_bytes()),
          "script_sha256": digest(Path(__file__).read_bytes()), "N": N, "G": G, "slots": SLOTS,
          "notes": "Each binade independently; arbitrary address, assignment & acceptance. "
                   "No measured performance, no exact-c input read here.",
          "order": ["vetoed_whole_rows", "mandatory_misses"], "summary": summary, "rows": rows})


if __name__ == "__main__":
    main()
