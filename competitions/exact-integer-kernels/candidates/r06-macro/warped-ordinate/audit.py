"""Independent directed RNE replay, finite root audit and direct obstruction for every low strip."""
from collections import Counter
from math import factorial
from pathlib import Path
import json
import struct
from natural import HERE, FLOW, PLAN, L, N, M, D, S, sha, decode, stamp, dump

Q=1<<192


def exp_up(x):
    # Positive |x| <= 16. At x/16 <= 1 each rounded-down term loses under 2
    # ticks by induction; tail after 56 terms < 2/57! < one Q192 tick.
    assert 0 < x <= 16*Q and 2*Q < factorial(57)
    lo=t=Q
    for i in range(1,57):
        t=t*x//(16*Q*i)
        lo+=t
    hi=lo+113
    for _ in range(4):
        lo,hi=lo*lo//Q,-(-hi*hi//Q)
    return lo,hi


def val(y):
    assert 0<y<0x7f800000
    return (N+y%N)<<(192+y//N-150)


def rne_replay(bank):
    count=0
    for e in range(-5,4):
        w=(e+127)*N
        h=1<<(192+e-23)
        steps={d:exp_up(h*d) for d in (1,D-1,D)}
        a,b=exp_up(h*N)
        for i in range(L*(L+1)):
            if i:
                x,z=steps[(1 if i%129==0 else 511 if i%129==128 else 512)]
                a,b=a*x//Q,-(-b*z//Q)
            d0,d1=Q*Q//(Q+b),-(-Q*Q//(Q+a))
            t0,t1=Q*(a*a-Q*Q)//(a*a+Q*Q),-(-Q*(b*b-Q*Q)//(b*b+Q*Q))
            for f,sign,low,high in (("exp",0,a,b),("exp",S,Q*Q//b,-(-Q*Q//a)),
                      ("sigmoid",0,Q-d1,Q-d0),("sigmoid",S,d0,d1),
                      ("tanh",0,t0,t1),("tanh",S,t0,t1)):
                r=bank[f,w+sign][i]
                assert r&S == (sign if f=="tanh" else 0)
                y=r&(S-1)
                assert val(y-1)+val(y)<2*low<=2*high<val(y+1)+val(y)
                count+=1
    return count


def root_audit():
    # The actual guard only sees q modulo 32. Exhaust residues of the
    # univariate polynomial, not table parameters or full machine words.
    stats=Counter()
    for a in range(32):
        for b in range(32):
            for c in range(32):
                mask=sum(1<<t for t in range(32) if (a*t*t+b*t+c)%32)
                full=sum(mask & (0x11111111<<r) == (0x11111111<<r) for r in range(4))
                assert not mask or full>=2
                stats["all_reject" if not mask else str(full)]+=1
    return dict(stats)


def seam(x,y):
    return x//N!=y//N or min(x%N,y%N)==0


def span(grid, pairs, pad):
    # Linear interpolation enclosure with a second independent bound:
    # arbitrary monotone changes inside each true rank endpoint pair.
    low=high=left=right=0
    bad=False
    for i,a in pairs:
        x,y=grid[i]
        low+=min(x*a,y*a)
        high+=max(x*a,y*a)
        left+=x*a
        right+=y*a
        bad=bad or seam(x,y)
    if not bad:
        low=max(low,min(left,right)-pad)
        high=min(high,max(left,right)+pad)
    assert low<=high
    return low,high


def contains(interval,mod):
    a,b=interval
    return -(-a//mod)<=b//mod


def pass_stride(grid,r):
    for i in range(r,32,4):
        if not contains(span(grid,[(i,1),(i+32,-2),(i+64,1)],8),64):
            return False
        if not contains(span(grid,[(i,-1),(i+32,3),(i+64,-3),(i+96,1)],16),2048):
            return False
    return True


def pass_smooth(grid,r):
    # Same residue along t=r mod 4. Scale s=5 so compare in Z/2^27.
    # An arc starts at an integer. Its largest overlap occurs at a start.
    mod=1<<27
    for d in (4,8):
        intervals=[]
        for t in range(r,128-2*d,4):
            a,b=span(grid,[(t,1),(t+d,-2),(t+2*d,1)],8)
            intervals.append((a-2,(b-a)+4))
        for start,_ in intervals:
            if sum((start-l)%mod<=width for l,width in intervals)>=8:
                return True
    return False


def direct(bank):
    # This is weaker than the main coupled tests: give every complete
    # class its own curvature, step, and unrestricted phase.
    summary=Counter()
    tan=[]
    for (f,w),ys in bank.items():
        if f=="tanh" and w&(S-1)==0x41000000:
            tan.append({"base":f"{w:08x}","early_max":f"{ys[4*129-1]:08x}",
                        "late_min":f"{ys[32*129]:08x}","late_max":f"{ys[-1]:08x}"})
        for j in range(128):
            grid=[(ys[i+j],ys[i+j+1]) for i in range(0,len(ys),129)]
            valid=0
            for r in range(4):
                if not pass_stride(grid,r):
                    summary["stride_veto"]+=1
                elif not pass_smooth(grid,r):
                    summary["smooth_veto"]+=1
                else:
                    summary["not_vetoed_classes"]+=1
                    valid+=1
            summary[f"strips_with_{valid}_possible_classes"]+=1
    return dict(summary),tan


def replay():
    start=stamp()
    note=json.loads((HERE/"natural.json").read_bytes())
    assert note["plan_sha256"]==PLAN==sha((HERE/"PLAN.md").read_bytes())
    assert note["flow_sha256"]==sha(FLOW.read_bytes())
    bank={(f,w):ys for f,w,ys in decode()}
    assert sha(b"".join(struct.pack(f"<{len(y)}I",*y) for y in bank.values()))==note["raw_u32le_sha256"]
    calls=rne_replay(bank)
    roots=root_audit()
    summary,tails=direct(bank)
    assert len(bank)==54 and calls==note["calls"]
    zero = sum(summary.get(f"strips_with_{x}_possible_classes",0) for x in (0,1))
    return {"started":start,"finished":stamp(),"script_sha256":sha(Path(__file__).read_bytes()),
            "rank_flow_sha256":note["flow_sha256"],"checked_rne":calls,
            "guard_polynomial_classes_mod32":roots,"direct":summary,
            "zero_capacity_strips":zero,"forced_misses":zero*128*512,"tanh_tail":tails}


if __name__=="__main__":
    result=replay()
    dump("audit.json",result)
    print(result)
