"""Charge all frozen paths on the immutable #50 public *developer* grid."""
from collections import defaultdict
import gzip
import json
import math
from zipfile import ZipFile

from screen import HERE, HI, LO, MANT, SHIFT, SIGN, data, digest, dump

ARCHES = ("rv32im", "thumbv6m")
FN = ("sigmoid", "tanh", "exp")
BASE_BYTES = (18960, 20500)
WEIGHTS = (.55, .30, .05)
ARC = HERE.parents[1]/"r05-resume/measurement/artifact-48755072668.zip"
ARC_SHA = "23fca8599904704734047723a341e658d65b3854d9b1a923ad7e14457e43c1df"
SRC50 = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
TABLE_SIZE = 144*52

# Before spills, helpers or real multiword arithmetic; one op even for a
# multiply, addition, comparison, literal+add, or shift that does not fit the machine word.
LEDGER = {
    "unsigned_magnitude_bias_range": (6, 7),
    "sigmoid_sign_choose_lane": (1, 2),
    "row_index_scale_52_table_base_and_address": (5, 5),
    "load_H_and_check_disabled": (2, 3),
    "low19_raw_extract": (2, 2),
    "load_inverse_center_B_and_rank_seed_A_F": (3, 3),
    "convert_B_to_raw_center_and_rank_quadratic_to_integer": (9, 9),
    "word_add_or_subtract_rank": (1, 1),
    "output_word_and_two_neighbors_use_H_binade": (7, 7),
    "load_L_C_meta_and_extract_lane_shift": (5, 5),
    "true_lower_midtick_and_difference_in_pulled_back_units": (5, 5),
    "scaled_horner_at_lower_cut_subtract_from_raw_and_sign": (9, 10),
    "upper_cut_increment_reuse_and_binary_compare": (5, 6),
    "tanh_restore_original_sign": (3, 3),
    "return": (1, 1),
    "fallback_tail_transfer_including_original_word_held": (1, 1),
}


def pricepaths(arch, f):
    a = ARCHES.index(arch)
    def cost(k):
        return LEDGER[k][a]
    def at(k):
        acc = 0
        for key in LEDGER:
            acc += 0 if ((f != "sigmoid" and key == "sigmoid_sign_choose_lane") or
                          (f != "tanh" and key == "tanh_restore_original_sign")) else cost(key)
            if key == k:
                return acc
        raise AssertionError(k)
    tail = cost("fallback_tail_transfer_including_original_word_held")
    return {
        "hit": at("return"),
        "outside": at("unsigned_magnitude_bias_range")+tail,
        "disabled": at("load_H_and_check_disabled")+tail,
        "rank_binade_failed": at("output_word_and_two_neighbors_use_H_binade")+tail,
        "lower_cut_failed": at("scaled_horner_at_lower_cut_subtract_from_raw_and_sign")+tail,
        "upper_cut_failed": at("upper_cut_increment_reuse_and_binary_compare")+tail,
    }


def masses(f, w):
    e, s, m = (w>>23)&255, w>>31, w&MANT
    n = 64 if 96 <= e <= 134 else 4
    j = m//((1 << 23)//n)
    t = 0.
    if e not in (0, 255):
        a = math.ldexp(1+j/n, e-127)
        b = math.ldexp(1+(j+1)/n, e-127)
        def norm(sd):
            den = sd*math.sqrt(2)
            return math.erfc(a/den)-math.erfc(b/den)
        t = (.9 if s else .1)*norm(3) if f == "exp" else (.8*norm(3)+.2*norm(1))/2
    return t, 1/(78*n) if 96 <= e <= 134 else 0., 1/(512*n)


def route(f, w):
    if f == "exp":
        return None
    z = (w & (SIGN-1))+(0x800000 if f == "tanh" else 0)
    return ((z-LO)>>SHIFT, 4 if f == "tanh" else (2 if w&SIGN else 1), z) if LO <= z < HI else None


def grid():
    assert digest(ARC.read_bytes()) == ARC_SHA
    with ZipFile(ARC) as z:
        metadata = json.loads(z.read("r05-public-portfolio.json"))
        lines = z.read("r05-public-portfolio.jsonl.gz")
    assert metadata["scope"] == ("custom diagnostic only; no score corpus, hard or seed; "
                                 "optimistic score proxy hard 1, size 0")
    assert metadata["source_sha256"]["50"] == SRC50 and metadata["raw_sha256"] == digest(lines)
    out, indices, matched = defaultdict(list), defaultdict(set), {}
    for line in gzip.decompress(lines).splitlines():
        arch, fn, w, ref, counts = json.loads(line)
        w, ref = int(w,16), int(ref,16)
        k = arch, fn
        assert w not in indices[k]
        indices[k].add(w)
        r = route(fn, w)
        if r is not None:
            row, bit, z = r
            if (fn,w) not in matched:
                rs = data(z)[0]
                want = rs[(bit.bit_length()-1)] | (w&SIGN if bit == 4 else 0)
                matched[fn,w] = want
            assert matched[fn,w] == ref
        out[k].append((masses(fn,w), counts["50"], r))
    assert set(out) == {(t,f) for t in ARCHES for f in FN}
    for (t,f), rows in out.items():
        assert len(rows) == 6728 and indices[t,f] == indices[ARCHES[0],f]
        for g in range(3):
            assert abs(math.fsum(p[g] for p,*_ in rows)-1.) < 1e-12
            old = math.fsum(p[g]*c for p,c,_ in rows)
            assert abs(old-metadata["targets"][t]["lanes"][f]["per_source"]["50"][g]) < 1e-10
    return out, digest(lines), len(matched)


def prepare(rows, g):
    # Arrays are independent of mode/price. Retain *whole-row* choices.
    r = defaultdict(lambda: [0.,0.])
    outside_i, outside_m, old = 0., 0., 0.
    for p, c, route_data in rows:
        m = p[g]
        old += m*c
        if route_data is None:
            outside_i += m*c
            outside_m += m
        else:
            row, bit, _ = route_data
            r[row,bit][0] += m
            r[row,bit][1] += m*c
    return old, outside_i, outside_m, r


def choose(arch, f, pack, permits, style, fixed_hit=None):
    old, outside_i, outside_m, bag = pack
    if f == "exp":
        return old, 0., 0
    paths = pricepaths(arch, f)
    h = paths["hit"] if fixed_hit is None else fixed_hit
    outside = paths["outside"] if style == "paid" else 0
    miss = paths["disabled"] if style == "paid" else 0
    if style == "2_outside":
        outside = 2
    all_off = outside_i + outside*outside_m
    deltas, m_by_row = defaultdict(dict), defaultdict(dict)
    for (i,bit),(m,i_cost) in bag.items():
        all_off += i_cost + miss*m
        deltas[i][bit] = (h-miss)*m - i_cost
        m_by_row[i][bit] = m
    decline, mass, n_on = 0., 0., 0
    for i,ds in deltas.items():
        opt = lambda mask: sum(d for b,d in ds.items() if b&mask)
        sel = min(permits[i], key=lambda k: (opt(k),k))
        decline += opt(sel)
        mass += sum(v for b,v in m_by_row[i].items() if b&sel)
        n_on += sum(b&sel != 0 and m_by_row[i][b] > 0 for b in ds)
    return all_off+decline, mass, n_on


def main():
    cert = (HERE/"screen.json").read_bytes()
    s = json.loads(cert)
    assert s["freeze_sha256"] == digest((HERE/"FREEZE.md").read_bytes())
    assert s["screen_sha256"] == digest((HERE/"screen.py").read_bytes())
    allowed = {
        "all_no_veto_or_binade_guard_gift": [list(range(8)) for _ in s["rows"]],
        "binade_precheck_only": [[i for i in range(8) if i & r["eligible_by_binade_mask"] == i]
                                 for r in s["rows"]],
        "inverse_cut_vetoes_and_binades": [r["possible_masks"] for r in s["rows"]],
    }
    dev, trace_hash, in_domain_distinct = grid()
    aggs = {(t,f,g): prepare(rows,g) for (t,f),rows in dev.items() for g in range(3)}
    size_sets = {
        "bank_only_no_code_no_closure_gift": (TABLE_SIZE,)*2,
        "whole_8KiB_including_exp_and_closure_hypothesis": (8192,)*2,
        "old_entire_link_plus_bank_only_code_gift": tuple(b+TABLE_SIZE for b in BASE_BYTES),
    }
    def ratios(ledger):
        r = math.exp(math.fsum(WEIGHTS[g]*math.log(row[0]/aggs[t,f,g][0])/6
                               for (t,f,g),row in ledger.items()))
        return {"no_size_component":r,
                **{k:r*math.prod(((65536+s)/(65536+b))**.25
                                for s,b in zip(S,BASE_BYTES,strict=True)) for k,S in size_sets.items()}}

    def assess(permits, style, fixed_hit=None):
        return {(t,f,g):choose(t,f,v,permits,style,fixed_hit) for (t,f,g),v in aggs.items()}

    scenarios = {
        "free_fallback_prefix_zero_hit": ("free",0),
        "free_fallback_prefix_20_hit": ("free",20),
        "free_fallback_prefix_scheduled_hit": ("free",None),
        "paid_fallback_prefix_scheduled_hit": ("paid",None),
    }
    report = {}
    for name, permits in allowed.items():
        report[name] = {}
        for label, (style,h) in scenarios.items():
            rows = assess(permits,style,h)
            report[name][label] = {"ratio":ratios(rows),
                                   "active_probability":{f"{t}/{f}/{g}":b for (t,f,g),(_,b,_) in rows.items()}}
    fixed_size = "whole_8KiB_including_exp_and_closure_hypothesis"

    def ceiling(permits, policy):
        def ratio(h):
            return ratios(assess(permits,policy,h))[fixed_size]
        l,h = 0.,128.
        assert ratio(h) > .9
        first = ratio(0.)
        if first <= .9:
            for _ in range(44):
                m = (l+h)/2
                if ratio(m) <= .9:
                    l = m
                else:
                    h = m
        return {"ratio_at_zero":first, "uniform_budget_to_reach_0p90":l if first<=.9 else None}

    possible_mass = {f"{t}/{f}/{g}":math.fsum(a[0] for (i,b),a in pack[3].items()
                      if any(k&b for k in allowed["inverse_cut_vetoes_and_binades"][i]))
                     for (t,f,g),pack in aggs.items()}
    dump("budget.json", {
        "scope": "Same-word developer comparison only, frozen Hard and tail cancel. Distinct "
                 "target/function/group lanes each choose their preferred allowable whole row mask. "
                 "That deliberately relaxes coupling between sigmoid and tanh in the final assembly, "
                 "but the two sigmoid signs within each lane share one row mask. Never pick on a per-word basis. "
                 "All selected allowed rows gifted exact coverage; no measured instructions or exact closure.",
        "fallback": "Failed path cost plus same-word full public #50 cost; #50 code is not linked or used as reference proof. "
                    "Exp uses original costs/semantics and no new dispatch, including in 8 KiB counterfactual.",
        "freeze_sha256":s["freeze_sha256"], "screen_result_sha256": digest(cert),
        "budget_script_sha256":digest((HERE/"budget.py").read_bytes()),
        "archive_sha256": ARC_SHA, "source_50_sha256": SRC50, "dev_trace_sha256": trace_hash,
        "developer_pairs":sum(map(len,dev.values())),
        "in_scope_distinct_function_words_with_box_RNE_against_dev":in_domain_distinct,
        "group_order":["Typical","Wide","Uniform"], "baseline_linked_bytes":BASE_BYTES,
        "baseline_dev_means":{f"{t}/{f}/{g}":v[0] for (t,f,g),v in aggs.items()},
        "ledger":LEDGER, "path_prices":{f"{t}/{f}":pricepaths(t,f) for t in ARCHES for f in FN if f!="exp"},
        "bank_bytes":TABLE_SIZE, "counterfactual_size_bytes_rv_then_m0":size_sets,
        "8KiB_bytes_left_for_all_code_and_exact_closure_and_exp":8192-TABLE_SIZE,
        "possible_domain_probability":possible_mass, "scenarios":report,
        "8KiB_complete_path_ceiling":{k:{m:ceiling(v,m) for m in ("free","2_outside","paid")}
                                     for k,v in allowed.items()},
    })
    for k,p in report.items():
        print(k, {j: round(r["ratio"][fixed_size],8) for j,r in p.items()})
    print("uniform complete path cost at 0.90:",
          {k:{m:ceiling(v,m) for m in ("free","2_outside","paid")} for k,v in allowed.items()})


if __name__ == "__main__":
    main()
