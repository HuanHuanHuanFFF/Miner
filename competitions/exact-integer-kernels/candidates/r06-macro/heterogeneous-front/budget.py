"""Frozen design only, same-word cost diagnostic; no scored, Hard or confirmation words."""

from collections import defaultdict
import gzip
import json
import math
from zipfile import ZipFile

from scan import HERE, FN, LO, HI, S, HALF, TABLE, FREEZE, digest, dump, hx

ZIP = HERE.parents[1] / "r05-resume/measurement/artifact-48755072668.zip"
ZIP_SHA = "23fca8599904704734047723a341e658d65b3854d9b1a923ad7e14457e43c1df"
SRC50 = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"
ISA = ("rv32im", "thumbv6m")
BASE_BYTES = dict(zip(ISA, (18960, 20500), strict=True))
TEXT = dict(zip(ISA, (372, 408), strict=True))
SCHED = dict(zip(ISA, ((30, 15, 6), (29, 15, 9)), strict=True))
WGT = (.55, .30, .05)
MODES = ("all", "real_possible", "q8_possible")
STYLES = ("zero_free_dispatch", "scheduled_hit_free_dispatch", "full_schedule",
          "full_schedule_every_not_vetoed")


def masses(f, w):
    exp, s, m = (w>>23)&255, w>>31, w&0x7fffff
    n = 64 if 96 <= exp <= 134 else 4
    k = m//((1<<23)//n)
    t = 0.
    if exp not in (0, 255):
        a, b = math.ldexp(1+k/n, exp-127), math.ldexp(1+(k+1)/n, exp-127)

        def normal(sigma):
            q = math.sqrt(2)*sigma
            return math.erfc(a/q)-math.erfc(b/q)
        t = (.9 if s else .1)*normal(3) if f == "exp" else .5*(.8*normal(3)+.2*normal(1))
    return t, 1/(78*n) if 96 <= exp <= 134 else 0., 1/(512*n)


def load_dev():
    assert digest(ZIP.read_bytes()) == ZIP_SHA
    with ZipFile(ZIP) as z:
        manifest = json.loads(z.read("r05-public-portfolio.json"))
        b = z.read("r05-public-portfolio.jsonl.gz")
    assert manifest["scope"] == ("custom diagnostic only; no score corpus, hard or seed; "
                                 "optimistic score proxy hard 1, size 0")
    assert manifest["source_sha256"]["50"] == SRC50 and manifest["raw_sha256"] == digest(b)
    lanes = {(t, f): {} for t in ISA for f in FN}
    for line in gzip.decompress(b).splitlines():
        t, f, wh, _out, steps = json.loads(line)
        w = int(wh, 16)
        assert w not in lanes[t, f]
        lanes[t, f][w] = steps["50"], masses(f, w)
    for (t, f), rows in lanes.items():
        assert len(rows) == 6728
        for g in range(3):
            assert abs(math.fsum(p[g] for _, p in rows.values())-1.) < 1e-12
            m = math.fsum(c*p[g] for c, p in rows.values())
            assert abs(m-manifest["targets"][t]["lanes"][f]["per_source"]["50"][g]) < 1e-10
    assert all(lanes[ISA[0],f].keys() == lanes[ISA[1],f].keys() for f in FN)
    return lanes, digest(b)


def index(w):
    m = w & (S-1)
    return (w & -HALF) if LO <= m < HI else None


def fees(t, style):
    if style == "zero_free_dispatch":
        return 0, 0, 0
    if style == "scheduled_hit_free_dispatch":
        return SCHED[t][0], 0, 0
    return SCHED[t]


def select(t, f, g, rows, allowed, mode, style, fallback_factor=1.):
    # Every eligible word in one whole half is billed identically when it is enabled,
    # including words where the old path would be less expensive. For a deliberately
    # optimistic bound let each group/ISA pick its own set of whole halves.
    hit, miss, outside = fees(t, style)
    old = 0.
    every_disable = 0.
    deltas, mass = defaultdict(float), defaultdict(float)
    for w, (c, p) in rows.items():
        b, k = index(w), p[g]
        old += k*c
        fallback = max(1., fallback_factor*c)
        every_disable += k*((miss if b is not None else outside)+fallback)
        if b is not None and (mode == "all" or allowed[f,b][mode]):
            deltas[b] += k*(hit-miss-fallback)
            mass[b] += k
    paying_every = style == "full_schedule_every_not_vetoed"
    enabled = {b for b, d in deltas.items() if paying_every or d < 0}
    return {
        "baseline": old,
        "model_changed": every_disable+math.fsum(deltas[b] for b in enabled),
        "all_possible_half_mass": math.fsum(mass.values()),
        "chosen_half_mass": math.fsum(mass[b] for b in enabled),
        "chosen_halves": [hx(b) for b in sorted(enabled) if mass[b] > 0],
    }


def main():
    src = (HERE/"natural.json").read_bytes()
    proof = json.loads(src)
    assert proof["freeze_sha256"] == FREEZE == digest((HERE/"FREEZE.md").read_bytes())
    allowed = {(r["function"],int(h["base"],16)): h for r in proof["rows"] for h in r["halves"]}
    assert len(allowed) == 864
    old, trace_hash = load_dev()
    stats = {}
    for mode in MODES:
        for style in STYLES:
            stats[mode,style] = {(t,f): [select(t,f,g,ws,allowed,mode,style) for g in range(3)]
                                 for (t,f),ws in old.items()}

    sizes = {
        "accounted_code_and_bank_only_no_closure_bytes": {t: TABLE+TEXT[t] for t in ISA},
        "hypothetical_entire_8KiB_including_closure": {t: 8192 for t in ISA},
        "overlay_bank_text_on_reference_engineering_bytes": {t: BASE_BYTES[t]+TABLE+TEXT[t] for t in ISA},
    }
    summary = {}
    for (mode, style), d in stats.items():
        proxy = math.exp(math.fsum(
            wg*math.log(r["model_changed"]/r["baseline"])/6
            for ps in d.values() for wg,r in zip(WGT,ps,strict=True)))
        summary.setdefault(mode,{})[style] = {
            "instruction_component_direct_ratio": proxy,
            **{name: proxy*math.prod(((65536+n)/(65536+BASE_BYTES[t]))**.25 for t,n in size.items())
               for name,size in sizes.items()},
        }
    # Independent design target for a genuinely new fallback. Scaling the exact
    # same-word instruction list is a sensitivity analysis, not a claim of existence.
    def sensitivity(alpha):
        log = math.fsum(WGT[g]*math.log(z["model_changed"]/z["baseline"])/6
                        for (t,f),ws in old.items() for g in range(3)
                        for z in [select(t,f,g,ws,allowed,"q8_possible","full_schedule",alpha)])
        return math.exp(log)*math.prod((65536+8192)/(65536+BASE_BYTES[t]) for t in ISA)**.25

    l, h = 0., 1.
    assert sensitivity(l) < .90 < sensitivity(h)
    for _ in range(30):
        m = (l+h)/2
        if sensitivity(m) <= .90:
            l = m
        else:
            h = m
    dump("budget.json", {
        "scope": "Only developer samples; not formal S, fixed Hard and tail factors cancel algebraically. "
                 "No scored words, no Hard or holdout, no compare member read. Miss pays original #50 "
                 "same-word cost plus explicit front when dispatched; it is NOT a linked or timed fallback. "
                 "Except the 'every_not_vetoed' scenario, gift independent each-group and each-ISA choice "
                 "of which whole eligible half charts to enable, never free per-word choice. Each enabled "
                 "half is gifted complete correctness. 'all' counterfactual ignores proof.",
        "zip_sha256": ZIP_SHA, "development_raw_sha256": trace_hash, "src50_sha256": SRC50,
        "natural_sha256": digest(src), "target_word_pairs": sum(map(len, old.values())),
        "weights_groups_typical_wide_uniform": WGT,
        "scheduled_costs_hit_disabled_outside": SCHED, "bank_bytes": TABLE,
        "size_only_and_free_transfers": "favorable counterfactuals, not measurements",
        "reference_size": BASE_BYTES, "scenario_sizes": sizes, "ratio": summary,
        "closure_sensitivity": {
            "scope": "8 KiB all-in, pay full scheduled dispatch/return, Q8 not-vetoed halves, "
                     "and scaled old instruction count (floor at one) as budget for each exact fallback.",
            "same_word_fallback_factor_max_to_reach_0_90": l,
            "bracket_upper": h, "at_half_speed_cost": sensitivity(.5),
            "at_three_quarters_cost": sensitivity(.75),
        },
        "details": {mode+"/"+style: {t+"/"+f: ps for (t,f),ps in d.items()}
                    for (mode,style),d in stats.items()},
    })
    for m,d in summary.items():
        print(m, json.dumps(d))
    print("closure factor needed at most", l)


if __name__ == "__main__":
    main()
