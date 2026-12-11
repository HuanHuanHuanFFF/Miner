"""Exact-c witnesses: minimum literal dyadic rank rows, without coefficient search.

Take the first 3/4 equally spaced distinct raw input words in each dyadic
node. An arbitrary real degree 1/2 polynomial has vanishing order 2/3
difference. One final nearest-integer rounding can change a difference by
at most 2/4 respectively. A strict violation *forces* a split, even with
free routing and infinitely precise coefficients. A passing node need not
actually work. Staged integer rounding and other shapes are not bounded.
"""

from collections import Counter
from contextlib import ExitStack
from fractions import Fraction
from functools import cache
import gzip
import json
from tempfile import TemporaryDirectory

from forward import (ARCH, FN, HASH, HERE, HI, LO, MANT, RUNTIME, SIGN, compile_dll,
                     history, hx, release, sha, stamp, unary, weight)


def census(lib):
    sig = unary(lib, "eik_sigmoid")
    tan = unary(lib, "eik_tanh")

    @cache
    def word(lane, w):
        return tan(w) if lane == 2 else sig(w | (lane << 31))

    reports, log = {}, []
    for degree, coeffs in ((1, (1,-2,1)), (2, (-1,3,-3,1))):
        width = (degree+1)*4  # literal words only; no compression assumed
        cap = 65536//width
        force = Counter()
        leaf = Counter()
        for lane in range(3):
            for base in range(LO, HI, MANT):
                lane_key = f"{lane}/{(base>>23)-127}"
                nodes = [(base,MANT)]
                while nodes:
                    w, n = nodes.pop()
                    s = (n-1)//(degree+1)
                    if s:
                        outs = [word(lane,w+j*s) for j in range(degree+2)]
                        diff = sum(a*b for a,b in zip(coeffs,outs))
                        if abs(diff) > 1<<degree:
                            nodes.extend(((w+n//2,n//2),(w,n//2)))
                            force[lane_key] += 1
                            log.append([degree,lane,hx(w),n,s,*(hx(v) for v in outs),diff])
                            continue
                    leaf[lane_key] += 1
        assert sum(leaf.values()) == sum(force.values()) + 3*((HI-LO)//MANT)
        count = sum(leaf.values())
        reports[str(degree)] = {
            "literal_b_per_row": width, "row_cap_before_code":cap,
            "minimum_rows":count, "minimum_table_bytes":count*width,
            "forced_split_by_lane_exponent":force, "leaf_lb_by_lane_exponent":leaf,
        }
    raw=b"".join(json.dumps(line,separators=(",",":")).encode("ascii")+b"\n" for line in log)
    zip_raw=gzip.compress(raw,mtime=0)
    (HERE/"forced-split-witnesses.jsonl.gz").write_bytes(zip_raw)
    return reports, {"cached_exact_calls":word.cache_info().misses, "count":len(log),
                     "raw_sha256":sha(raw),"gzip_sha256":sha(zip_raw)}


def cover():
    """Gift current accepts any cost, leave all other calls free on #50."""
    import math
    h = history()
    raw = gzip.decompress((HERE/"dual-isa.jsonl.gz").read_bytes())
    receipt = json.loads((HERE/"receipt.json").read_bytes())
    assert sha(raw) == receipt["dual-isa_trace"]["raw_sha256"]
    d = {}
    for line in raw.splitlines():
        shape,a,f,w,v,n,p = json.loads(line)
        k = (a, f)
        w, v = int(w,16), int(v,16)
        assert h[k][w][1]==p
        d.setdefault(shape,{}).setdefault(k,{})[w] = bool(v)
    report={}
    for shape, sub in d.items():
        report[shape]={}
        for cost in (1, 8, 16, 24):
            out=0.
            for (a,f), mask in sub.items():
                b, q = [0.]*3,[0.]*3
                for w, (_,x) in h[a,f].items():
                    for j,v in enumerate(weight(w)):
                        b[j]+=v*x
                        q[j]+=v*(min(x,cost) if mask[w] else x)
                out+=sum(z*math.log(y/x) for z,x,y in zip((.55,.30,.05),b,q))
            report[shape][str(cost)]=math.exp(out/6)
    return report


def main():
    start=stamp()
    for f in ("template.c","eik.h"):
        assert sha((RUNTIME/f).read_bytes())==HASH[f]
    with TemporaryDirectory(prefix=".sf-lower-",dir=HERE) as tmp, ExitStack() as stack:
        from pathlib import Path
        lib=compile_dll(Path(tmp),RUNTIME/"template.c","exact")
        stack.callback(release,lib)
        models, raw = census(lib)
    receipt={"meaning":__doc__,"start":start,"end":stamp(),"seed":None,
             "script_sha256":sha((HERE/"discrete_bound.py").read_bytes()),
             "driver_sha256":sha((HERE/"forward.py").read_bytes()),
             "template_sha256":HASH["template.c"],"header_sha256":HASH["eik.h"],
             "domain":"3 monotone output projections; [1/8,8) in each original input; binary32",
             "fixed_grid":"root each input binade; recursive dyadic splits only upon strict proof",
             "lower_bounds":models,"witnesses":raw,
             "coverage_only_ratios_gift_cost_to_existing_accepts":cover()}
    (HERE/"bound-receipt.json").write_bytes((json.dumps(receipt,indent=2)+"\n").encode("ascii"))
    for degree, child in models.items():
        print(f"degree {degree}: at least {child['minimum_rows']} literal rows, "
              f"{child['minimum_table_bytes']} B before any code")
    print(f"exact-c calls: {raw['cached_exact_calls']}")
    print("coverage-only ratios",receipt["coverage_only_ratios_gift_cost_to_existing_accepts"])


if __name__=="__main__":
    main()
