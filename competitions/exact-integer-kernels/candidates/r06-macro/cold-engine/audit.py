"""Independent rational midpoint certificate and reverse budget from the retained trace."""
from collections import Counter, defaultdict
from fractions import Fraction as F
import gzip
import json
import math
from model import HERE, SIGN, U, sha
from measure import density


def natural(w):
    # sigma has a leading linear term at a midpoint; q0 is its exact inverse.
    z = F(0x800000 | (w & 0x7fffff), 1 << (150-((w >> 23) & 255)))
    q0 = (2-z)/(2+z)
    h = 1-z+z*z/2
    # Strict alternating bounds on exp(-z) for 0<z<1.
    l = h-z**3/6
    r = l+z**4/24
    assert 0 < z < 1 and 0 < q0 < l < r < 1
    order = 25 if w & SIGN else 24
    linear = (q0 if w & SIGN else 1)/(1+q0)
    assert (linear*(2 << order)).denominator == 1 and int(linear*(2 << order)) & 1
    assert int(q0*(1 << 60)) == int(l*(1 << 60)) == int(r*(1 << 60))
    return h, q0, l, r


def main():
    raw = json.loads((HERE/"result.json").read_bytes())
    for p, digest in raw["files"].items():
        assert sha(HERE/p) == digest
    wits = {int(z["w"], 16) for z in raw["q60_witnesses"]}
    assert len(wits) == 19
    for w in wits:
        natural(w)
    h, q0, l, r = natural(0xb3800000)
    # The q0 separator lies strictly inside the tightest 75-bit grid cell.
    # At 76 it is outside; no sweep, two adjacent certificates suffice by nesting.
    def gaps(p):
        assert (h*(1 << p)).denominator == 1
        return [(h-x)*(1 << p) for x in (q0, l, r)]
    b, c = gaps(75), gaps(76)
    assert 1 < b[2] < b[1] < b[0] < 2
    assert 2 < c[2] < c[1] < 3 < c[0] < 4
    # tanh: six input binades force the lift even at a rounding-cell seam.
    assert F(15, 2*U) > F(3, 2*(1 << 30))
    assert F(1, 2*U) > F(3, 2*(1 << 34))
    obs = defaultdict(Counter)
    seen = set()
    with gzip.open(HERE/"trace.jsonl.gz", "rt", encoding="ascii") as file:
        for row in map(json.loads, file):
            name, text, dev, stage = row[:4]
            f, w = ("exp", "sigmoid", "tanh").index(name), int(text, 16)
            assert (f,w) not in seen
            seen.add((f,w))
            forced = f == 2 and 115 <= (w >> 23 & 255) < 121
            if forced:
                assert stage in ("lift", "unresolved")
            if not dev:
                continue
            for isa, j in (("rv32im", 7), ("thumbv6m", 10)):
                n, old, low = row[j:j+3]
                assert (low is not None) == (stage in ("lift", "unresolved"))
                extra = n-low if low is not None else 0
                for group, p in density(f, w).items():
                    cell = obs[isa+"_"+name+"_"+group]
                    cell["base"] += p*old
                    cell["extra_only"] += p*extra
                    cell["forced_only"] += p*extra*forced
                    cell["prefix"] += p*n
    assert len(seen) == 22632
    assert len(obs) == 18
    size = raw["conditional"]["prefix_only_size_factor"]

    def ratio(mode, share):
        # All work EXCEPT the observed incremental replay cost is replaced
        # by an imagined share of same-group development baseline. No inputs
        # from the difficult group; its ratio and the tail ratio stay 1.
        total = 0.
        for label, x in obs.items():
            weight = dict(typical=.55, wide=.30, uniform=.05)[label.split("_")[-1]]
            total += weight*math.log(share+x[mode]/x["base"])/6
        return size*math.exp(total)

    assert abs(ratio("prefix", 0)-raw["conditional"]["combined"]) < 1.e-10
    budget = {}
    for k in ("extra_only", "forced_only"):
        lo, hi = .000001, 1.
        assert ratio(k, lo) < .90 < ratio(k, hi)
        # Algebraic break-even, not a design parameter.
        for _ in range(48):
            mid = (hi+lo)/2
            if ratio(k, mid) > .90:
                hi = mid
            else:
                lo = mid
        budget[k] = {"max_hot_share": lo, "at_unchanged_hot": ratio(k, 1.)}
    data = {"observations_sha256": sha(HERE/"result.json"), "audit_sha256": sha(HERE/"audit.py"),
            "word": "b3800000", "grid_q_min_bits": 76,
            "gap_order": "2^p times (h-q0,h-l,h-r); h=1-z+z^2/2; l<exp(-z)<r",
            "gap75": list(map(str, b)), "gap76": list(map(str, c)),
            "q60_verified": len(wits), "tanh_forced_words": 2*6*(1 << 23),
            "tanh_forced_wide_fraction": "6/39", "tanh_forced_even_ideal_Q32_words": 2*2*(1 << 23),
            "budget_note": "conditional: charge only the paired extra instructions, size as probe, omit target projection, final fallback, wrappers; remaining cost is a common fraction of same-group #50",
            "budget": budget, "weighted_instructions": obs}
    (HERE/"audit.json").write_bytes((json.dumps(data, indent=2)+"\n").encode("ascii"))
    print(budget)


if __name__ == "__main__":
    main()
