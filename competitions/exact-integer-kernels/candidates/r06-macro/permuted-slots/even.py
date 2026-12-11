"""An even address multiplier has forced repetitions. Include A=0 as well."""
import gzip
import json
from math import prod
import sys
from orbits import HERE,PARENT,N,M,W,intervals,sha,save


def step2(b):
    # All even multipliers: labels repeat every half-binade, forming pairs.
    return (N-b[N//2]+1)//2


def step4(b):
    # Multiples of four: every quarter-period gives four identical labels;
    # two directed bounds for quarter gaps and only half of the diameters
    # when counting unordered pairs.
    return max(0,N-((N//4)+b[N//4]+b[N//2]//2))


def double_cover(b):
    # If A = 2*odd, its phase mod N/2 hits each position exactly twice.
    # Pair two address phases separated by W/4 in the reduced word. Both
    # phases lie in the same slot of width W/2. Together with their copies
    # they are a group of four, with pair gaps N/2, d or N/2-d.
    worst = N
    for x in range(1,M*2,2):
        d = (W//4)*x
        assert d < N//2
        count = b[N//2]//2 + min(N//2,b[d]) + min(N//2,b[N//2-d])
        worst = min(worst,max(0,N-(N//4+count)))
    return worst


def run():
    out = []
    doc = json.loads((HERE/"chains.json").read_bytes())
    evidence = gzip.decompress((HERE/"covers.jsonl.gz").read_bytes())
    for r,w in zip(doc["rows"],map(json.loads,evidence.splitlines()),strict=True):
        limits = {}
        active = {N//4,N//2}|{x*(W//4) for x in range(1,2*M,2)}
        for (l,h),v in zip(intervals(),w["band_caps"],strict=True):
            for d in [z for z in active if l<=z<=h]:
                limits[d]=v
                active.remove(d)
        assert not active
        pair = step2(limits)
        multi = max(pair,step4(limits))
        twice = max(pair,double_cover(limits))
        even = min(multi,twice)
        out.append({"f":r["f"],"base":r["base"],"odd":r["combined"],"all_even_pair":pair,
                    "divisible_by_four":multi,"twice_odd":twice,"any_even":even,
                    "any_multiplier":min(even,r["combined"])})
    totals = {k:sum(r[k] for r in out) for k in out[0] if k not in ("base","f")}
    sys.path.insert(0,str(PARENT))
    import price
    lanes,_ = price.history()
    ratios = {}
    for miss in ("free","tag","post"):
        moments = [price.tally(xs,f,g,{int(q["base"],16):N-q["any_multiplier"]
                   for q in out if q["f"]==f},8,miss) for (a,f),xs in lanes.items() for g in range(3)]
        instruction = prod((b/a)**(price.POWERS[i%3]/6) for i,(a,b,_) in enumerate(moments))
        ratios[miss] = [instruction*prod((65536+s+b)/(65536+t)
                        for s,t in zip(price.FRONT,price.OLD))**.25 for b in (4096,2048)]
    return {"driver":sha("even.py"),"chains":sha("chains.json"),"limits":sha("covers.jsonl.gz"),
            "parent_prices":sha("prices.json"),"totals":totals,
            "price_private_then_shared":ratios,"rows":out}


if __name__=="__main__":
    doc = run()
    print(doc["totals"],doc["price_private_then_shared"])
    save("even.json",doc)
