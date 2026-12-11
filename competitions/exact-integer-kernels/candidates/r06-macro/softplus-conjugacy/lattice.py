"""Reachability in the native-exp lattice versus ideal reduced dyadic phase."""
from collections import Counter, defaultdict
from functools import lru_cache
import math
from time import perf_counter

from interval import HERE, L, Q_BITS, Q, Walk, boxmul, cmp, digest, dump, exp
from interval import hx, output, parts, plus1, seed_word, signed_input, stamp

WIDTH = 1 << 14
BASES = (0x3d000000, 0x3f000000, 0x3f800000, 0x40000000, 0x40800000,
         0x41000000, 0x41800000, 0x42000000, 0x42800000, 0x42b00000, 0x42b80000)
SPANS = [(w, w+WIDTH) for w in BASES] + [(0x40fffc00, 0x41000000)]


def mn(h, a, b):
    # v midpoint <=> sqrt(exp(left)*exp(right)). No logarithm in the proof.
    assert cmp(a, h) < 0 and cmp(h, b) < 0
    if h[1]*h[1] < a[0]*b[0]:
        return 0
    assert h[0]*h[0] > a[1]*b[1], (h, a, b)
    return 1


def review(f, H, a, b, out=None):
    y = output(f, H) if out is None else out
    a0, b0 = output(f, a), output(f, b)
    flip = f == "D"
    assert (a0 >= y >= b0) if flip else (a0 <= y <= b0)
    pick = mn(H, a, b)
    return {"wanted": hx(y), "outputs_at_two_inputs": [hx(a0), hx(b0)],
            "nearest_index": pick, "gap": y not in (a0, b0),
            "nearest_wrong": y != (a0, b0)[pick],
            "adjacent_output_rank_jump": abs(a0-b0)}


def seed_v(w):
    n, p = parts(w)
    z = math.ldexp(n, -p)
    # Only a guess of the indices. Every endpoint and pick is certified below.
    return z + math.log1p(math.exp(-z))


def native(H, guess, walker, f="D", out=None):
    w = seed_word(guess)
    n, p = parts(w)
    if math.ldexp(n,-p) > guess:
        w -= 1
        n,p = parts(w)
    a = walker(n, p)
    if cmp(a, H) > 0:
        w -= 1
        n, p = parts(w)
        a = walker(n, p)
    b = boxmul(a, walker.oracle(1, p))
    if cmp(b,H) < 0:
        w += 1
        n,p = parts(w)
        a = walker(n,p)
        b = boxmul(a, walker.oracle(1,p))
    assert cmp(a, H) < 0 and cmp(H, b) < 0
    return w, review(f, H, a, b, out)


@lru_cache(None)
def last_tick(p):
    k = int(math.ldexp(math.log(2), p))
    assert cmp(exp(k,p), (2*Q, 2*Q)) < 0 and cmp(exp(k+1,p), (2*Q, 2*Q)) > 0
    return k


def reduced(H, guess, p, walker, f, out=None):
    n = H[0].bit_length() - 1 - Q_BITS
    assert n == H[1].bit_length() - 1 - Q_BITS
    k = max(0, math.floor(math.ldexp(guess-n*math.log(2),p)))
    k = min(k, last_tick(p))
    a = tuple(v << n for v in walker(k, p))
    if cmp(a,H) > 0:
        k -= 1
        a = tuple(v << n for v in walker(k, p))
    assert k >= 0
    b = boxmul(a, walker.oracle(1, p)) if k < last_tick(p) else (Q << (n+1),)*2
    return (n,k,p), review(f,H,a,b,out)


def count(c, desc, r):
    c[desc+":words"] += 1
    for k, v in (("gap",r["gap"]), ("nearest_wrong",r["nearest_wrong"]),
                 ("reachable_but_nearest_wrong",r["nearest_wrong"] and not r["gap"])):
        c[desc+":"+k] += v
    j = desc + ":max_adjacent_output_jump"
    c[j] = max(c[j], r["adjacent_output_rank_jump"])


def range_mark():
    def first(l, h, test):
        assert not test(l) and test(h)
        while h-l > 1:
            m = (l+h)//2
            if test(m):
                h = m
            else:
                l = m
        return [hx(l),hx(h)]

    e1, e8 = exp(1,0), exp(8,0)
    H = lambda w: plus1(exp(*parts(w)))
    long = (0x42800000, 0x43000000)
    g = exp(1,21)
    out = {
        "v_above_one": first(0x3f000000,0x3f800000,lambda w:cmp(H(w),e1)>0),
        "v_above_eight": first(0x40800000,0x41000000,lambda w:cmp(H(w),e8)>0),
        # True v > z; lock when its excess is less than half the next z word.
        "v_native_lock_at_z": first(0x41000000,0x41800000,
            lambda w:cmp(boxmul(exp(*parts(w)), (g[0]-Q,g[1]-Q)), (Q,Q))>0),
    }
    for key, rank in (("D_rounded_subnormal", L-1), ("D_at_most_2pow17_subnormal_ticks",1<<17),
                      ("D_rounds_to_zero",0)):
        target = Q << 150
        def test(w):
            a,b = H(w)
            return cmp((a*(2*rank+1),b*(2*rank+1)), (target,target)) > 0
        out[key] = first(*long,test)
    out["exp_at_negative_z_rounds_to_zero"] = first(*long,
        lambda w:cmp(exp(*parts(w)), (Q << 150,)*2)>0)
    assert out["D_rounds_to_zero"] == out["exp_at_negative_z_rounds_to_zero"]
    return out


def edge_record(w, a, row):
    return {"common_z":hx(w), "chart":"D", "function_input":hx(signed_input(w,"D")),
            "two_native_exp_inputs_in_decreasing_value_order":[hx(a+0x80000000),hx(a+1+0x80000000)],
            **row}


def run():
    st = stamp()
    start = perf_counter()
    ws = {}
    spans = []
    bins = defaultdict(Counter)
    for lo,hi in SPANS:
        original,native_g = Walk(),Walk()
        phase = {(f,p): Walk() for f,p in (("D",23),("D",24),("S",22),("S",23),("T",29),("T",30))}
        if lo != BASES[0]:
            phase = {k: v for k,v in phase.items() if k[0] == "D"}
        c = Counter()
        for w in range(lo,hi):
            H = plus1(original(*parts(w)))
            g = seed_v(w)
            got = output("D",H)
            a, row = native(H,g,native_g,out=got)
            ep = (a >> 23)-127
            count(c,"D:native",row)
            count(bins[ep],"D:native",row)
            for k, b in (("gap", row["gap"]), ("reachable_bad_nearest", row["nearest_wrong"] and not row["gap"])):
                if b:
                    item = edge_record(w,a,row)
                    ws.setdefault("native:"+k+":phase_binade_"+str(ep),item)
                    if w >= 0x41800000:
                        ws.setdefault("native:after_lock:"+k,item)
            for (f,p), walk in phase.items():
                label = f+":reduced_Q"+str(p)
                a,row = reduced(H,g,p,walk,f,got if f=="D" else None)
                count(c,label,row)
                if f == "D":
                    count(bins[ep],label,row)
                for k,b in (("gap",row["gap"]),("reachable_bad_nearest",not row["gap"] and row["nearest_wrong"])):
                    if b:
                        item = {"common_z":hx(w), "chart":f, "function_input":hx(signed_input(w,f)),
                                "left_phase_n_k_p":a, **row}
                        ws.setdefault(label+":"+k,item)
                        if f == "D":
                            ws.setdefault(label+":"+k+":phase_binade_"+str(ep),item)
        spans.append({"common_z_half_open":[hx(lo),hx(hi)],"counts":c})
    assert not any(r["counts"]["D:reduced_Q24:gap"] for r in spans)
    assert "D:reduced_Q23:gap" in ws and "T:reduced_Q29:gap" in ws
    assert "T:reduced_Q30:reachable_bad_nearest" in ws and "D:reduced_Q24:reachable_bad_nearest" in ws
    assert spans[0]["counts"]["S:reduced_Q23:gap"] == spans[0]["counts"]["T:reduced_Q30:gap"] == 0
    controls = range_mark()
    w0 = int(controls["v_above_one"][1],16)
    bridge = []
    for w in range(w0,w0+1024):
        H = plus1(exp(*parts(w)))
        a,row = native(H,seed_v(w),Walk())
        k = "first_gap_bridge:"+hx(w)
        ws[k] = edge_record(w,a,row)
        bridge.append(k)
        if row["gap"]:
            break
    assert ws[bridge[-1]]["gap"]
    for k,(l,h) in controls.items():
        for w in (int(l,16),int(h,16)):
            H = plus1(exp(*parts(w)))
            a,row = native(H,seed_v(w),Walk())
            ws[f"edge:{k}:{hx(w)}"] = edge_record(w,a,row)
    o = {"start":st,"end":stamp(),"seconds":perf_counter()-start,
         "sources":{n:digest((HERE/n).read_bytes()) for n in ("interval.py","lattice.py")},
         "counts_by_complete_natural_slice":spans,"counts_by_true_phase_binade":bins,
         "exact_first_raw_range_edges_bracket":controls,"first_gap_bridge_from_v_gt_one":bridge,"finite":ws,
         "scope":"No official inputs. Outward exp for source, both adjacent native inputs, and ideal reduced dyadic lattice. "
                 "Seeds only locate nearby indices. Projections use no rounded D. S/T precision census in first slice only."}
    dump("lattice.json",o)
    print("natural words",sum(s["counts"]["D:native:words"] for s in spans))
    for k in ("native:gap:phase_binade_0","native:reachable_bad_nearest:phase_binade_-1","native:after_lock:gap",
              "D:reduced_Q23:gap","D:reduced_Q24:reachable_bad_nearest","T:reduced_Q29:gap",
              "T:reduced_Q30:reachable_bad_nearest"):
        print(k,ws.get(k))
    print("range", controls)
    print("first gap",len(bridge),ws[bridge[-1]])


if __name__ == "__main__":
    run()
