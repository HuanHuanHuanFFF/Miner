"""Read-only inputs: independently replay the archived strip and research-price evidence."""

from collections import Counter, defaultdict
from fractions import Fraction as F
import gzip
import json
import math
import struct

from scan import HERE, digest, dump
from budget import load_dev


def p2(k):
    return F(1 << k) if k >= 0 else F(1, 1 << -k)


def normal_word(w):
    assert 0 < (w>>23) < 255
    return ((w & 0x7fffff) + 0x800000)*p2((w>>23)-150)


def exponential(z):
    """Use 192-bit directed arithmetic and charge a positive geometric tail."""
    s = 1 << 192
    x = int(z*s)
    assert 0 < z <= 32 and x == z*s
    lterm = hterm = total_l = total_h = s
    for k in range(1, 145):
        dl = s*k
        lterm = (lterm*x)//dl
        hterm = -(-hterm*x//dl)
        total_l += lterm
        total_h += hterm
    rem = F(hterm, s)*z/145/(1-z/146)
    return F(total_l,s), F(total_h,s)+rem


def certify_word(fn, w, y):
    z = normal_word(w & 0x7fffffff) * (2 if fn == "tanh" else 1)
    s = w >> 31
    a, b = exponential(z)
    if fn == "exp":
        low, high = (1/b, 1/a) if s else (a, b)
    elif fn == "sigmoid":
        low, high = (1/(1+b), 1/(1+a)) if s else (a/(1+a), b/(1+b))
    else:
        low, high = (a-1)/(a+1), (b-1)/(b+1)
    assert (y >> 31) == (s if fn == "tanh" else 0)
    k = y & 0x7fffffff
    assert (normal_word(k-1)+normal_word(k))/2 < low <= high < (normal_word(k)+normal_word(k+1))/2


def open_groups(intervals, exempt=None):
    """Same minimum as greedy earliest upper, obtained by ordered intersections."""
    out = []
    for a, b, i in sorted((a,b,i) for i,(a,b) in enumerate(intervals) if i != exempt):
        if a > b:
            return None
        if not out or a > out[-1]:
            out.append(b)
        elif b < out[-1]:
            out[-1] = b
    return len(out)


def replay():
    proof_blob = (HERE/"natural.json").read_bytes()
    proof = json.loads(proof_blob)
    orig = (HERE/"natural.u32le.gz").read_bytes()
    raw = gzip.decompress(orig)
    assert digest(orig) == proof["gzip_sha256"] and digest(raw) == proof["raw_sha256"]
    assert digest((HERE/"FREEZE.md").read_bytes()) == proof["freeze_sha256"]
    D = proof["slope_endpoint_denominator"]
    pos = (0,511,512,1023)
    blocks = struct.iter_unpack("<4I", raw)
    necessary, symbolic, walls = {}, set(), {}
    n = 0
    summary = defaultdict(Counter)
    keys = [(f,s+w) for f in ("exp","sigmoid","tanh") for s in (0,0x80000000)
            for w in range(0x3d000000,0x41800000,0x100000)]
    for (f, base), r in zip(keys, proof["rows"], strict=True):
        assert (r["function"],int(r["base"],16)) == (f,base)
        ys = [next(blocks) for _ in range(1024)]
        n += 4*len(ys)
        # All-ordered-pairs formulation gives lower from transposed upper.
        ixs = [(i,j,D//(pos[j]-pos[i])) for j in range(1,4) for i in range(j)]
        lo = [max((v[j]-1-v[i])*d for i,j,d in ixs) for v in ys]
        hi = [min((v[j]+1-v[i])*d for i,j,d in ixs) for v in ys]
        tag = f + ("-" if base >> 31 else "+")
        cnt = summary[tag]
        for k, h in enumerate(r["halves"]):
            a, b = 512*k, 512*(k+1)
            l, u = max(lo[a:b]), min(hi[a:b])
            ql = max(-32768, math.ceil(F(l*256,D)))
            qu = min(32767, math.floor(F(u*256,D)))
            w = base + a*1024
            assert (h["base"],h["lower"],h["upper"]) == (f"{w:08x}",l,u)
            assert h["block_local_impossible"] == sum(x > y for x,y in zip(lo[a:b],hi[a:b],strict=True))
            assert (l<=u, ql<=qu, [ql,qu]) == (h["real_possible"],h["q8_possible"],h["q8_A_range"])
            necessary[f,w] = (l<=u, ql<=qu)
            cnt["real_halves"] += l<=u
            cnt["q8_halves"] += ql<=qu
            if l > u:
                for cert in h["certificate"]:
                    j = (int(cert["block"],16)-base)//1024
                    assert list(ys[j]) == [int(x,16) for x in cert["outputs"]]
                    assert cert["strip"] == [lo[j],hi[j]]
                    for p,wstr,uvalue in zip(pos,cert["words"],ys[j],strict=True):
                        assert int(wstr,16) == base+j*1024+p
                        symbolic.add((f,int(wstr,16),uvalue))
        # Test both sides of any cut, dropping at most the one struck block.
        left, right = zip(lo,hi,strict=True), zip(reversed(lo),reversed(hi),strict=True)
        def check(bits):
            l, u = -10**60, 10**60
            ok = [True]
            for x,y in bits:
                l,u = max(l,x), min(u,y)
                ok.append(l<=u)
            return ok
        L, R = check(left), check(right)
        cuts = [c for c in range(1024) if L[c] and R[1023-c]]
        assert r["gift_block_cut"] == (cuts[0] if cuts else None)
        cnt["no_contiguous_cut_allowing_one_exception"] += not cuts

        empty = [i for i in range(1024) if lo[i]>hi[i]]
        steps = list(zip(lo,hi,strict=True))
        assert empty == r["requires_failure_blocks"]
        if empty:
            assert r["disjoint_blocks"] is None
            go = len(empty)==1 and open_groups(steps,empty[0]) <= 2
            exact_go = go
        else:
            disjoint = r["disjoint_blocks"]
            assert all(hi[u]<lo[v] for u,v in zip(disjoint,disjoint[1:]))
            assert len(disjoint) == open_groups(steps)
            go = len(disjoint) <= 3  # deliberately weaker original relaxation
            exact_go = len(disjoint)<=2 or (len(disjoint)==3 and any(
                open_groups(steps,j)<=2 for j in disjoint))
            if len(disjoint) >= 4 and (tag not in walls or (f,base)==("exp",0x3f800000)):
                # Keep a short witness: four unconstrained slopes conflict after
                # waiving either endpoint or any other one low-tail block.
                quart = disjoint[:4]
                if (f,base)==("exp",0x3f800000):
                    quart = [0,256,512,768]   # memorable, independent equal spacings
                    assert all(hi[u]<lo[v] for u,v in zip(quart,quart[1:]))
                walls[tag] = {"parent_row": f"{base:08x}", "four_blocks": [
                    {"word":f"{base+1024*i:08x}", "d" : ys[i][3]-ys[i][0],
                     "outputs":[f"{u:08x}" for u in ys[i]], "full_strip":[lo[i],hi[i]],
                     "simple_endpoint_strip":[str(F(ys[i][3]-ys[i][0]-1,1023)),
                                              str(F(ys[i][3]-ys[i][0]+1,1023))]}
                    for i in quart]}
                for i in quart:
                    symbolic.update((f,base+1024*i+d,v) for d,v in zip(pos,ys[i],strict=True))
        assert r["two_noncontiguous_with_one_wholly_gifted"] == go
        assert not exact_go or go
        assert not cuts or exact_go
        cnt["original_relaxed_veto"] += not go
        cnt["exact_arbitrary_assignment_veto"] += not exact_go
    assert next(blocks,None) is None and n==proof["native_calls"]
    for f,w,y in sorted(symbolic):
        certify_word(f,w,y)
    return n, len(symbolic), necessary, walls, summary, digest(proof_blob)


def economics(eligible):
    old, raw_hash = load_dev()
    r = json.loads((HERE/"budget.json").read_bytes())
    assert raw_hash == r["development_raw_sha256"]
    price_nolink = ((7284, 18960), (7320, 20500))
    sizes = {name: [table[t] for t in ("rv32im","thumbv6m")] for name,table in r["scenario_sizes"].items()}
    assert sizes["accounted_code_and_bank_only_no_closure_bytes"] == [7284,7320]
    word_calls = 0
    for mode, group in r["ratio"].items():
        for style, got in group.items():
            ratios = defaultdict(list)
            for (isa,f), lane in old.items():
                fee = ((30,15,6) if isa=="rv32im" else (29,15,9))
                if style=="zero_free_dispatch":
                    fee = (0,0,0)
                elif style=="scheduled_hit_free_dispatch":
                    fee = fee[0],0,0
                parts = defaultdict(list)
                for w,(c,p) in lane.items():
                    parts[w-w%524288].append((c,p))
                for g in range(3):
                    changes, baselines = [], []
                    word_calls += len(lane)
                    for w,items in parts.items():
                        allowed = eligible.get((f,w))
                        c = math.fsum(cost*p[g] for cost,p in items)
                        prob = math.fsum(p[g] for _,p in items)
                        base = c + prob*fee[1 if allowed is not None else 2]
                        if allowed is not None and (mode=="all" or allowed[mode=="q8_possible"]):
                            hit = fee[0]*prob
                            base = hit if style=="full_schedule_every_not_vetoed" else min(hit,base)
                        baselines.append(c)
                        changes.append(base)
                    ratios[g].append(math.fsum(changes)/math.fsum(baselines))
            coef = math.prod(v**(w/6) for g,w in enumerate((.55,.30,.05)) for v in ratios[g])
            assert abs(coef-got["instruction_component_direct_ratio"]) < 2e-12
            for name,sz in sizes.items():
                z = coef*((65536+sz[0])*(65536+sz[1])/
                          ((65536+price_nolink[0][1])*(65536+price_nolink[1][1])))**.25
                assert abs(z-got[name]) < 2e-12
    return word_calls


def main():
    n, names, eligible, walls, summary, bound_hash = replay()
    checks = economics(eligible)
    report = {
        "arithmetic_audit_outputs_checked": n, "independent_directed_RNE_words": names,
        "independent_price_term_checks_including_reuse": checks,
        "natural_json_sha256": bound_hash, "budget_json_sha256": digest((HERE/"budget.json").read_bytes()),
        "noncontiguous_relaxation": "original also lets one block be removed but only vetoes if "
                                    "a greedy list has >=4 disjoint nonempty strips, or void blocks force veto. "
                                    "Exact audit tries removing each of a forced disjoint triple when needed.",
        "counts": summary, "four_block_witnesses": walls,
    }
    dump("audit.json", report)
    print(n,names,checks)
    print(json.dumps(summary))
    print(json.dumps(walls["exp+"]))


if __name__=="__main__":
    main()
