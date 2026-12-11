"""Finite natural obstruction to the particular mixed address. No curvature."""
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
N, P, STEP = 2**23, 2**32, 1024


def compatible(ys, s):
    # A*t*STEP + B (mod 2**32) lies in [Y_t*D,(Y_t+1)*D).
    # Intersect slope intervals for all differences. Neither an assigned
    # intercept nor a common phase is required to pass this necessary test.
    D = 1 << s
    left = [(0,P//STEP-1)]
    for i in range(1,len(ys)):
        for j in range(i):
            gap = i-j
            u = (ys[i]-ys[j])*D % P
            scale = gap*STEP
            right = []
            # 0 <= gap*STEP*A < gap*P. Include either end of a wrapping interval.
            for shift in range(-1,gap+1):
                lo = -((D-1-u-shift*P)//scale)
                hi = (u+D-1+shift*P)//scale
                for a,b in left:
                    x,y = max(a,lo), min(b,hi)
                    if x <= y:
                        right.append((x,y))
            left = right
            if not left:
                return False
    return True


def min_runs(ys,s):
    ways = [0]
    for j in range(1,len(ys)+1):
        ways.append(1+min(ways[i] for i in range(j) if compatible(ys[i:j],s)))
    return ways[-1]


def check(f,base,ends,ref,verify):
    assert ends[0] != ends[1]
    s = 32-abs(ends[0]-ends[1]).bit_length()
    records = []
    for b in range(0,1024,64):
        first = base+b*8192
        ys = []
        for i in range(8):
            w = first+STEP*i
            y = ref(w)
            verify(f,w,y)
            ys.append(y)
        runs = min_runs(ys,s)
        records.append({"address_start": f"{first:08x}", "rne": [f"{y:08x}" for y in ys], "runs_min": runs})
    return {"f": f, "base": f"{base:08x}", "smax": s, "end_rne": [f"{y:08x}" for y in ends],
            "blocked": any(r["runs_min"]>2 for r in records), "samples": records}


def receipt(records):
    dd = {"stamp": datetime.now().astimezone().isoformat(timespec="seconds"),
          "sha256": sha256(Path(__file__).read_bytes()).hexdigest(), "stride": STEP, "grid": len(records)*128,
          "vetoed": {f:sum(r["blocked"] for r in records if r["f"]==f) for f in ("exp","sigmoid","tanh")},
          "rows": records}
    (HERE/"cuts.json").write_bytes((json.dumps(dd,separators=(",",":"))+"\n").encode())
    print(dd["vetoed"])
