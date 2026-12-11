"""Unavoidable misses if a translated accumulator keeps just one slope.

Allow even real relative curvatures in [-2,2] and arbitrary row origins.
Use translation, not a bound on Taylor fitting error, to exclude dense rows.
"""
from fractions import Fraction as F
from math import ceil,floor
from design import T,Q,M,interval,power,sha,save

ERR = Q//2+129
STEP = 1024
GRID = 1<<24


def profiles(g,i):
    _,ends=interval(g,i)
    b=power(ends[0])
    if b!=power(ends[1]):
        return None
    # G = continuous true word rank times Q. Bound G' and M*G'' using
    # monotone magnitude of the first derivative and the log derivative.
    scale=Q<<(-b)
    velocities=[]
    rates=[]
    for y in ends:
        if g==2:
            velocities.append(scale*(1-y*y))
            rates.append(-2*y)
        else:
            sign=1-2*g
            velocities.append(sign*scale*y*(1-y))
            rates.append(sign*(1-2*y))
    vmin,vmax=floor(min(velocities)),ceil(max(velocities))
    curv=[r*v for r in rates for v in (vmin,vmax)]
    kmin,kmax=floor(min(curv)),ceil(max(curv))
    out=[]
    # h = lag+1 distinct accepted integer offsets force two gaps of
    # length >= lag/2. The extremal pair forces the slope interval.
    for lag in range(STEP,2*T,STEP):
        pad=F(2*ERR,lag)+F(2*((1<<31)+T),1<<24)
        a=[z/F(256+d,256) for d in (-2,2) for z in (vmin-pad,vmax+pad)]
        assert min(a)*max(a)>0
        delta=F(4*M*ERR,(lag//2)**2)
        candidates=[q/u for q in (kmin-delta,kmax+delta) for u in (min(a),max(a))]
        lo=max(-2*GRID,floor(min(candidates)*GRID))
        hi=min(2*GRID,ceil(max(candidates)*GRID))
        assert lo<=hi
        out.append([lo,hi])
    return out


def worst(rows):
    base=0
    events={}
    for r in rows:
        if r is None:
            base+=2*T
            continue
        base+=STEP
        for lo,hi in r:
            events[lo]=events.get(lo,0)+STEP
            events[hi+1]=events.get(hi+1,0)-STEP
    best,where=base,None
    for x in sorted(events):
        base+=events[x]
        if base>best:
            best,where=base,x
    return len(rows)*2*T-best,where


def run():
    charts=[[profiles(g,i) for i in range(128)] for g in range(3)]
    tests={}
    for blocks in (1,2,4,8):
        n=128//blocks
        cases=[[worst(rows[k:k+n]) for k in range(0,128,n)] for rows in charts]
        misses=[sum(m for m,_ in chart) for chart in cases]
        tests[blocks]={"block_misses_and_maximizing_grid":cases,"by_chart":misses,
                       "all_signed":sum(misses)+misses[-1]}
    # With outward GRID rounding, replacing a still smaller power of two
    # by zero preserves inclusion in every interval where it was admitted.
    powers=[0,*[sg*(1<<j) for sg in (-1,1) for j in range(26)]]
    fixed={}
    for name,options in (("unit",[-GRID]),("row_oracle_shift",powers)):
        parts=[]
        for rows in charts:
            parts.append(sum(2*T-max(STEP*(1+sum(lo<=x<=hi for lo,hi in r)) for x in options)
                             for r in rows if r is not None))
        fixed[name]={"by_chart":parts,"all_signed":sum(parts)+parts[-1]}
    return {"driver":sha("limit.py"),"source":sha("design.py"),"step":STEP,
            "grid":GRID,"error":ERR,"thresholds":"STEP+1, 2*STEP+1, ..., 63*STEP+1",
            "note":"Each equal contiguous block gets its own real lambda [-2,2]. Bound only for a single nonwrapping affine lift and correction, arbitrary declines. Seams free.",
            "tests":tests,"fixed_or_per_row_shift":fixed}


if __name__=="__main__":
    r=run()
    save("limit.json",r)
    for blocks,v in r["tests"].items():
        print(blocks,v["by_chart"],v["all_signed"])
    print(r["fixed_or_per_row_shift"])
