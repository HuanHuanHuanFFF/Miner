"""Read only the archived #50 developer trace; apply explicit hypothetical prices."""

from collections import Counter, defaultdict
import gzip
import json
import math
from pathlib import Path
from zipfile import ZipFile

from screen import FN, HERE, SIGN, Model, digest, guard, mode, write_json

ARC = HERE.parents[1]/"r05-resume/measurement/artifact-48755072668.zip"
ARC_HASH = "23fca8599904704734047723a341e658d65b3854d9b1a923ad7e14457e43c1df"
SOURCE = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
ISA = ("rv32im","thumbv6m")
LANES = [(t,f) for t in ISA for f in FN]
BASE_BYTES = (18960,20500)  # Linked sizes reported in footprint-budget/result.json.
WG = (0.55,0.30,0.05)
OUT = 4  # mask, unsigned range-sub, compare/branch, transfer.

LEDGER = {
    "raw_dispatch": 3,
    "raw_to_unsigned_row_and_phase_after_dispatch": 8,
    "exp_sign_branch": 1,
    "orient_negative_row_and_phase": 5,
    "g/k split, 2 address shifts and 2 base adds, 4 load words, 3 exponent/mantissa decode": 13,
    "precenter_multiply_and_floor": 1,
    "center_phase": 1,
    "4 Horner multiply-floor-and-add pairs": 8,
    "last_exponent_multiply_and_floor": 1,
    "negative_n_and_selector_branch": 2,
    "nonzero-capable_selector_path": 4,
    "R offset, address and two load words": 4,
    "phase right shift, beta shift, subtract": 3,
    "W, W2, W4 multiply-floor": 3,
    "G (3 adds/subs and 1 multiply-floor)": 4,
    "I, D multiply-floor": 2,
    "sigmoid_sign_exit": 1,
    "positive_sigmoid_project": 2,
    "tanh_project": 3,
    "RNE window through guard": 12,
    "RNE pack and return with variable scale": 6,
    "RNE pack and return with fixed scale": 5,
    "tanh_restore_sign": 2,
    "guard_failure_handoff": 1,
}


def fees(f,w,b):
    """Each boxed multiply-floor, wide scalar op or ideal bit-index is just one unit."""
    if b is None:
        return None
    s = bool(w&SIGN)
    _N, p, _E, _s, n, _h = b
    before = sum(list(LEDGER.values())[:9])
    # The sum includes both exp-specific and negative orientation charges.
    before -= int(f!="exp") + 5*int(f=="exp" and not s)
    if f!="exp":
        before += 18 + (4 if n>-11 else 0)
        before += (1 if s else 3) if f=="sigmoid" else 3
    assert p==40 or f!="tanh"
    success = before+12+(6 if f=="exp" or (f=="sigmoid" and s) else 5)+2*(f=="tanh")
    decline = before+12+1
    return before,success,decline


def weights(f,w):
    e, s = (w>>23)&255, w>>31
    n = 64 if 96<=e<=134 else 4
    wide = 1/(78*n) if 96<=e<=134 else 0.
    uniform = 1/(512*n)
    if e==0 or e==255:
        return (0.,wide,uniform)
    j = (w&0x7fffff)//((1<<23)//n)
    a,b = math.ldexp(1+j/n,e-127),math.ldexp(1+(j+1)/n,e-127)
    def normal(sd):
        den = sd*math.sqrt(2)
        return math.erfc(a/den)-math.erfc(b/den)
    ty = (.9 if s else .1)*normal(3) if f=="exp" else .5*(.8*normal(3)+.2*normal(1))
    return ty,wide,uniform


def main():
    blob = (HERE/"state.u64le").read_bytes()
    screened = json.loads((HERE/"screen.json").read_bytes())
    assert digest(blob)==screened["bank_sha256"]
    m = Model(blob)
    assert digest(ARC.read_bytes()) == ARC_HASH
    with ZipFile(ARC) as z:
        d = json.loads(z.read("r05-public-portfolio.json"))
        compressed = z.read("r05-public-portfolio.jsonl.gz")
    assert d["source_sha256"]["50"]==SOURCE and digest(compressed)==d["raw_sha256"]
    lanes, memo, profiles = defaultdict(list), {}, {f:Counter() for f in ("exp+","exp-","sigmoid+","sigmoid-","tanh")}
    for line in gzip.decompress(compressed).splitlines():
        t,f,w,_ref,n = json.loads(line)
        w = int(w,16)
        if (f,w) not in memo:
            b = m.box(f,w)
            g = fees(f,w,b)
            hit = b is not None and guard(b,f) is not None
            memo[f,w] = (weights(f,w),g,hit)
            if g is not None:
                v = profiles[mode(f,w)]
                v["entered"] += 1
                v["decline"] += int(not hit)
                v[f"hit_price_{g[1]}"] += int(hit)
                v[f"prefix_price_{g[0]}"] += 1
        a,g,hit = memo[f,w]
        lanes[t,f].append((a,g,hit,n["50"],w))
    assert set(lanes)==set(LANES)
    assert all(len(L)==len({row[4] for row in L})==6728 for L in lanes.values())

    def means(pay):
        z = {}
        for k,L in lanes.items():
            ns = [pay(g,h,n) for a,g,h,n,w in L]
            z[k] = [math.fsum(a[i]*n for (a,*_),n in zip(L,ns,strict=True)) for i in range(3)]
        return z

    unity = means(lambda g,h,n:1.)
    assert all(max(abs(x-1) for x in v)<2e-12 for v in unity.values())
    base = means(lambda g,h,n:n)
    for t,f in LANES:
        expected = d["targets"][t]["lanes"][f]["per_source"]["50"]
        assert max(abs(a-b) for a,b in zip(expected,base[t,f],strict=True))<2e-11
    domain = means(lambda g,h,n:float(g is not None))

    def proxy(stat, sizes):
        logs = [a*math.log(b) for v in stat.values() for a,b in zip(WG,v,strict=True)]
        return math.exp(math.fsum(logs)/6)*math.prod((1+s/65536)**.25 for s in sizes)

    dev = proxy(base,BASE_BYTES)

    def ratio(pay, size):
        return proxy(means(pay),(size,size))/dev

    def paid(g,h,n,prem=0):
        return OUT+n if g is None else g[1] if h else g[2]+n+prem

    def fullhit(g,h,n,k):
        return OUT+n if g is None else k

    left,right = 1., 128.
    for _ in range(46):
        middle = (left+right)/2
        if ratio(lambda g,h,n:fullhit(g,h,n,middle),8192)<=.9:
            left = middle
        else:
            right = middle

    res = {
        "scope": "hypothetical developer ratio with Hard/tail held neutral; no retired candidate instructions",
        "archive_sha256": ARC_HASH,
        "public_50_source_sha256": SOURCE,
        "developer_archive_trace_sha256": d["raw_sha256"],
        "footprint_base_bytes_rv32im_m0p": list(BASE_BYTES),
        "bank_sha256": digest(blob),
        "budget_script_sha256": digest(Path(__file__).read_bytes()),
        "linear_operation_price": LEDGER,
        "prices_not_architecture": "multiply with truncation, ideal CLZ/bit-index, double-word ALU and variable shifts all cost 1; preloaded base pointers/constants and no spills; no retirement lower bound",
        "means_order": ["Typical-dev","Wide-dev","Uniform-dev"],
        "baseline_means": {"/".join(k):v for k,v in base.items()},
        "in_domain_mass": {f:domain["rv32im",f] for f in FN},
        "unique_developer_inputs_by_mode": {k:dict(v) for k,v in profiles.items()},
        "scenarios": {
            "max_uniform_all_hit_8KiB_4_outside_at_0p90": left,
            "gift_RNE_return_hits_outside_dispatch_and_no_code_or_closure_bytes": ratio(
                lambda g,h,n:n if g is None else g[0],len(blob)),
            "gift_same_before_RNE_with_8KiB_whole": ratio(lambda g,h,n:n if g is None else g[0],8192),
            # Subtract every op up to (j,L), including dispatch, but leave
            # post-row sign decisions. The per-lane word is needed for exp sign.
            "front_row_given_and_RNE_free_only_table_bytes": ratio_with_free_rows(
                lanes,proxy,dev,len(blob)),
            "paid_full_guard_same_word_50_as_fallback_price_8KiB_whole": ratio(paid,8192),
            "paid_full_guard_same_word_50_as_fallback_price_only_table_bytes": ratio(paid,len(blob)),
            "paid_full_guard_plus128_on_each_in_domain_decline_8KiB_whole": ratio(
                lambda g,h,n:paid(g,h,n,prem=128),8192),
            "free_choose_faster_hit_or_baseline_8KiB_whole": ratio(
                lambda g,h,n:min(n,g[1]) if h else n,8192),
        },
        "fallback": "old same-word price is a placeholder for an independent complete closure, not a dependence on #50 code; no fallback measured or linked",
    }
    write_json("budget.json",res)
    print(json.dumps(res,indent=2))


def ratio_with_free_rows(lanes,proxy,dev,size):
    stat = {}
    for (t,f),L in lanes.items():
        def saved(w):
            return (17 if w&SIGN else 12) if f=="exp" else 16
        values = [n if g is None else g[0]-saved(w) for a,g,h,n,w in L]
        stat[t,f] = [math.fsum(a[i]*v for (a,*_),v in zip(L,values,strict=True))
                     for i in range(3)]
    return proxy(stat,(size,size))/dev


if __name__=="__main__":
    main()
