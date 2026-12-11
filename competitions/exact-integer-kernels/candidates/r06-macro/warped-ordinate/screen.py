"""Uniform bounds for a quadratic in a wrapped 16-bit coordinate; no development data."""
import gzip
import json
from pathlib import Path
from natural import HERE, FLOW, PLAN, FN, S, N, M, L, D, sha, stamp, dump, decode

U = 1<<19       # projects low32 >> s for 0 <= s <= 13
ALL = (1<<32)-1


def good(n,h,bound):
    """No-split triples guaranteed if centered step magnitude <= M/bound."""
    bad = sum(2*((steps+bound-1)//bound) for steps in ((n-1-i)//h for i in range(h)))
    return n-2*h-bad


G = [good(L,h,5) for h in range(1,5)]
J = [good(32,h,3) for h in range(1,3)]


def arc_cap(a,b,valid,h):
    # Count maximum depth on the projected circle. Endpoints are integral.
    events,base = [],0
    for i in range(len(a)-h*2):
        if not(valid[i] and valid[i+h] and valid[i+2*h]):
            base+=1
            continue
        x,y = a[i]-2*a[i+h]+a[i+2*h], b[i]-2*b[i+h]+b[i+2*h]
        width = abs(x-y)+20
        if width>=U-1:
            base+=1
            continue
        l = (min(x,y)-10)%U
        r = (l+width)%U
        if l>r:
            base+=1
        # start before end at same coordinate
        events.extend((l*2,r*2+1))
    depth=peak=base
    for e in sorted(events):
        depth += 1-2*(e&1)
        peak=max(peak,depth)
    return peak


def no_wrap(a,b,v):
    # One h from 1..4 works; each missing position destroys at most 3 triples.
    caps = [arc_cap(a,b,v,h) for h in range(1,5)]
    loss = max(0,min((g-c+2)//3 for g,c in zip(G,caps)))
    # For a zero-only guard, at least two mod-4 classes must be complete.
    # The same h works for each of the four subprogressions.
    masks=[0,0]
    for c in range(4):
        for h in (1,2):
            if arc_cap(a[c::4],b[c::4],v[c::4],h)>=J[h-1]:
                masks[h-1] |= 1<<c
    return L-loss,caps,masks


def candidates(x,y,rad,multiple):
    # Bits represent C*A^2 modulo 32. Target differences are 64*i or 192*i mod 2048.
    low,hi = -(-(min(x,y)-rad)//64), (max(x,y)+rad)//64
    if hi-low>=31:
        return ALL
    result=0
    mul = 1 if multiple==1 else 11   # inverse of 3 mod 32
    for k in range(low,hi+1):
        result |= 1<<((k*mul)&31)
    return result


def four(a,b,v,i):
    x0,x1,x2,x3=a[i::32]
    y0,y1,y2,y3=b[i::32]
    v0,v1,v2,v3=v[i::32]
    z0 = candidates(x0-2*x1+x2,y0-2*y1+y2,8,1) if v0 and v1 and v2 else ALL
    z1 = candidates(x1-2*x2+x3,y1-2*y2+y3,8,1) if v1 and v2 and v3 else ALL
    z2 = candidates(2*x0-3*x1+x3,2*y0-3*y1+y3,12,3) if v0 and v1 and v3 else ALL
    z3 = candidates(x0-3*x2+2*x3,y0-3*y2+2*y3,12,3) if v0 and v2 and v3 else ALL
    # A nonempty OR is necessary for >=3 hits. AND necessary for all four.
    return z0|z1|z2|z3, z0&z1&z2&z3


def analyze(a,b,v):
    smooth,depth,stepmasks=no_wrap(a,b,v)
    triples,quads = zip(*(four(a,b,v,i) for i in range(32)))
    free,locked,guard_bits=64,0,0
    # Count by integer curvature residue. This is a necessary bound, not fitting.
    for k in range(32):
        bit = 1<<k
        cnt = sum(bool(x&bit) for x in quads)
        possible = 64+cnt+sum(bool(x&bit) for x in triples)
        free=max(free,possible)
        if cnt<16:
            continue
        full=sum(1<<c for c in range(4) if all(z&bit for z in quads[c::4]))
        if any((full&s).bit_count()>=2 for s in stepmasks):
            guard_bits |= bit
            locked=max(locked,4*cnt)
    direct=min(smooth,free)
    guard_wide = any(s.bit_count()>=2 for s in stepmasks)
    return {"cap": [smooth,direct,smooth if guard_wide else 0,min(direct,locked)],
            "depth":depth,"complete_masks":stepmasks,"stride_only":free,
            "eligible_curve_mask":f"{guard_bits:08x}"}


def endpoints(ys,j):
    a,b=ys[j::L+1],ys[j+1::L+1]
    # At a rank exactly at a power of two the true value may be on either side.
    v=[bool(x&(N-1) and y&(N-1) and x//N==y//N) for x,y in zip(a,b,strict=True)]
    return a,b,v


def main():
    start=stamp()
    ref=(HERE/"natural.json").read_bytes()
    assert json.loads(ref)["flow_sha256"]==sha(FLOW.read_bytes())
    assert sha((HERE/"PLAN.md").read_bytes())==PLAN
    details,lanes=[],[]
    examples={}
    for f,w,ys in decode():
        strips=[analyze(*endpoints(ys,j)) for j in range(L)]
        record={"function":f,"base":f"{w:08x}",
                "hits_max":[sum(v)*D for v in zip(*(r["cap"] for r in strips))],
                "zero_cap_strips":[sum(x==0 for x in v) for v in zip(*(r["cap"] for r in strips))]}
        lanes.append(record)
        details.extend(strips)
        if w==0xbf800000:
            examples[f]=strips[0]
    assert len(details)==54*L
    path=HERE/"strip-limits.jsonl.gz"
    records=b"".join((json.dumps(d,separators=(",",":"))+"\n").encode() for d in details)
    path.write_bytes(gzip.compress(records,mtime=0))
    totals=[sum(v) for v in zip(*(r["hits_max"] for r in lanes))]
    print(start,stamp(),G,J,totals,[54*N-x for x in totals])
    print(examples)
    for f in FN:
        print(f,[sum(v) for v in zip(*(r["hits_max"] for r in lanes if r["function"]==f))])
    dump("screen.json",{"started":start,"finished":stamp(),"natural_json_sha256":sha(ref),
        "plan_sha256":PLAN,"script_sha256":sha(Path(__file__).read_bytes()),
        "strips_sha256":sha(path.read_bytes()),"guaranteed_triples_free":G,"guaranteed_triples_mod4":J,
        "caps":["no_wrap_s0_13","free_mask_s5","zero_guard_s0_13","zero_guard_s5"],
        "scope":"Upper bounds on hits; not solutions or measured counts.",
        "central_domain":54*N,"total_caps":totals,"forced_misses":[54*N-x for x in totals],
        "examples_bf800000_strip_zero":examples,"lanes":lanes})


if __name__=="__main__":
    main()
