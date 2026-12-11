"""Use the rule's 64 KiB limit instead of granting unlimited zero-cost spill."""
from price import Relax, sha, save


def evaluate():
    model = Relax()
    # At legal sizes up to 65536, the horizontal extension added in price.py
    # is never needed. Dropping it prevents huge affine covers saturating the cap.
    model.slopes, model.bias = model.slopes[:-1],model.bias[:-1]
    fixed = (18,3)
    scenarios = []
    for rv,m0 in [(fixed,(18,3)),(fixed,(24,7)),(fixed,(28,10)),
                  (fixed,(30,14)),((20,3),(30,14)),((20,3),(35,18))]:
        scenarios.append([rv,m0,model.ratio(rv,m0)])
    thresholds = []
    for stage in (3,7,10,14,18):
        lo,hi = 1.,60.
        for _ in range(15):
            mid = (lo+hi)/2
            if model.ratio(fixed,(mid,stage)) < .90:
                lo = mid
            else:
                hi = mid
        pair = [model.ratio(fixed,(p,stage)) for p in (lo,hi)]
        assert pair[0] < .90 < pair[1]
        thresholds.append([stage,lo,hi,pair])
    return {"driver":sha("constrained.py"),"parent":sha("price.json"),
            "price_code":sha("price.py"),"size_limit":model.limit,
            "relaxed_nodes":len(model.mass),"scenarios":scenarios,"frontier_at_RV_18_3":thresholds}


if __name__ == "__main__":
    d = evaluate()
    save("constrained.json",d)
    print(d["scenarios"],[v[:3] for v in d["frontier_at_RV_18_3"]])
