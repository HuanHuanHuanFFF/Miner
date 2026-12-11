"""Optimistic screen: one lifted MUL encodes both slope and origin.

python -B rank_coupled.py

Give the exact coarse output bucket (2,048 adjacent output words) for free.
Try Y = bucket + rank_offset, where rank_offset is the low-product quotient
plus a free error in {-1,0,1}. The
table stores ONLY the coefficient A; the low product is A*z + common Phi,
and z is word, magnitude word offset, or offset from this bucket's left.
No new table density or benchmark data. Offline screen, not a C fast path.
"""

from collections import defaultdict
import json
from pathlib import Path
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

import numpy as np

from exp_leaf import c_oracle
from quotient import HERE, N, PARENT, PARENT_SHA, sha, ptr
from sig_rank import START


MOD = 1 << 32
BUCKET = 2048
COORS = ("raw_word", "domain_offset", "free_local_offset")


def hull(points, upper):
    vertices = []
    for x, v in points:
        while len(vertices) > 1:
            i, p = vertices[-2]
            j, q = vertices[-1]
            cross = (j-i)*(v-q) - (x-j)*(q-p)
            if (cross < 0 if upper else cross > 0):
                break
            vertices.pop()
        vertices.append((x,v))
    return np.array(vertices, dtype=np.int64).T


def row_params(out, lo, hi, bias, corr):
    arr = out[lo:hi].astype(np.int64)-bias
    changes = np.flatnonzero(np.diff(arr))+1
    first = [0, *map(int,changes)]
    last = [*(i-1 for i in first[1:]), hi-lo-1]
    ranks = [int(arr[j]) for j in first]
    assert ranks[-1]-ranks[0] > 2*corr
    l = [max(0,r-corr) for r in ranks]
    h = [r+corr+1 for r in ranks]
    up = hull(zip(first,l),True)
    down = hull(zip(last,h),False)
    clipped = hull(zip(last,[min(BUCKET,v) for v in h]),False)
    assert hi-lo>1
    return {"lo":lo, "length":hi-lo, "lo0":l[0], "loend":l[-1], "hi0":h[0], "hiend":h[-1],
            "hu":up, "hd":down, "hdclip":clipped}


def feasible(row, q):
    s = 1 << q
    step = row["length"]-1
    c = MOD >> q
    alo = -((min(c,row["hi0"])*s-1-row["loend"]*s)//step)
    ahi = ((min(c,row["hiend"])*s-1-row["lo0"]*s)//step)
    if ahi<alo:
        return ()
    a = np.arange(max(1,alo),ahi+1,dtype=np.int64)
    xx, yy = row["hu"]
    lo = (yy*s-a[:,None]*xx).max(axis=1)
    xx, yy = row["hdclip"] if q==21 else row["hd"]
    hi = (yy*s-1-a[:,None]*xx).min(axis=1)
    ok = lo<=hi
    return a[ok],lo[ok],hi[ok]


def intervals(solve, origin):
    if not solve:
        return []
    a,lo,hi = solve
    start = (lo-origin*a) & (MOD-1)
    end = start+(hi-lo)
    arcs = list(zip(map(int,start),map(int,np.minimum(end,MOD-1)),strict=True))
    arcs += [(0,int(e)-MOD) for e in end[end>=MOD]]
    union = []
    for l,h in sorted(arcs):
        if union and l <= union[-1][1]+1:
            union[-1] = union[-1][0],max(union[-1][1],h)
        else:
            union.append((l,h))
    return union


def maxima(starts, ends, masses):
    """One common integral Phi. No double count: per-row intervals are a union."""
    if not starts:
        return {"words":0,"buckets":0,"phase":"0x00000000"}
    keys = np.array(starts+ends,dtype=np.int64)
    w = np.array(masses+[-n for n in masses],dtype=np.int64)
    ct = np.array([1]*len(starts)+[-1]*len(ends),dtype=np.int64)
    order = np.argsort(keys)
    keys = keys[order]
    last = np.r_[keys[1:]!=keys[:-1],True]  # only after all same-phase changes
    indexes = np.flatnonzero(last)
    wc = np.cumsum(w[order])[indexes]
    rc = np.cumsum(ct[order])[indexes]
    j = int(np.argmax(wc))
    return {"words":int(wc[j]),"buckets":int(rc[j]),"phase":f"0x{int(keys[indexes[j]]):08x}"}


def hull_check(out, row, bias, corr):
    r = out[row["lo"]:row["lo"]+row["length"]].astype(np.int64)-bias
    for q in (12,17,21):
        scale = 1 << q
        l = np.maximum(0,r-corr)*scale
        h = np.minimum(MOD,(r+corr+1)*scale)-1
        d = len(r)-1
        amin = max(1,-((int(h[0])-int(l[-1]))//d))
        amax = (int(h[-1])-int(l[0]))//d
        x = np.arange(len(r),dtype=np.int64)
        check = {}
        for a in range(amin,amax+1):
            p, u = int((l-a*x).max()),int((h-a*x).min())
            if p<=u:
                check[a] = (p,u)
        sol = feasible(row,q)
        got = {int(a):(int(p),int(u)) for a,p,u in zip(*sol,strict=True)} if sol else {}
        assert got == check


def audit_raw_max(out, bounds, best, corr):
    """Independent pointwise audit of the selected raw-word optimum, not the hull/sweep."""
    q = best["q"]
    phi = int(best["common_phase"]["raw_word"]["phase"],16)
    cnt, mass = 0,0
    for l,h,bias in bounds:
        r = out[l:h].astype(np.int64)-bias
        d, s = len(r)-1, 1 << q
        la,lb = max(0,int(r[0])-corr)*s,max(0,int(r[-1])-corr)*s
        ha,hb = min(MOD,(int(r[0])+corr+1)*s)-1,min(MOD,(int(r[-1])+corr+1)*s)-1
        aa = np.arange(max(1,-((ha-lb)//d)),(hb-la)//d+1,dtype=np.int64)
        left = (aa*(START+l)+phi) & (MOD-1)
        right = left+aa*d
        for a,t in zip(aa[(left>=la)&(left<=ha)&(right>=lb)&(right<=hb)],
                       left[(left>=la)&(left<=ha)&(right>=lb)&(right<=hb)],strict=True):
            pure = ((t+a*np.arange(len(r),dtype=np.int64))&(MOD-1))>>q
            if (np.abs(pure-r)<=corr).all():
                cnt += 1
                mass += len(r)
                break
    expect = best["common_phase"]["raw_word"]
    assert cnt==expect["buckets"] and mass==expect["words"]
    return {"q":q,"phase":expect["phase"],"buckets":cnt,"words":mass,"mismatch":0}


def worker(build):
    assert sha(PARENT)==PARENT_SHA
    oracle = c_oracle(build,PARENT,"coupled")
    out = np.empty(N,np.uint32)
    oracle(0,START,N,ptr(out))
    assert (np.diff(out)<=1).all()
    grid = (out >> 11) << 11
    starts = [0,*map(int,np.flatnonzero(np.diff(grid))+1)]
    ends = starts[1:]+[N]
    bounds = [(l,h,int(grid[l])) for l,h in zip(starts,ends,strict=True)]
    report = {"scope":"positive sigmoid [1,2), absolute 2048-output-word buckets, input dispatcher FREE",
        "quotient_qs":list(range(22)), "buckets":len(bounds),"words":N,
        "table_payload_u32_coeff_bytes":4*len(bounds),
        "oracle_sha256":PARENT_SHA,"ref_word_sha256_le":sha(out.astype("<u4").tobytes()),
        "seed":None,"preconditions":"all words in each selected bucket; common global bias Phi and shift; arbitrary independent row slopes",
        "screens":{},"independent_raw_optimum_audit":{}}
    assert (int(out.max()) & (BUCKET-1))>=1024 or len(bounds)>2  # interior full bucket exists
    for corr in (0,1):
        rows = [row_params(out,l,h,b,corr) for l,h,b in bounds]
        for j in (0,len(rows)//2,len(rows)-1):
            hull_check(out,rows[j],bounds[j][2],corr)
        entries = []
        for q in range(22):
            sets = {c:([],[],[]) for c in COORS}
            free_words,free_count = 0,0
            for row in rows:
                sol = feasible(row,q)
                if not sol or not len(sol[0]):
                    continue
                base = row["lo"]
                free_words += row["length"]
                free_count += 1
                for co,origin in zip(COORS,(START+base,base,0),strict=True):
                    le,he,ms = sets[co]
                    for l,h in intervals(sol,origin):
                        le.append(l)
                        he.append(h+1)
                        ms.append(row["length"])
            counts = {co:maxima(*sets[co]) for co in COORS}
            entries.append({"q":q,"per_row_free_phi_words":free_words,
                            "per_row_free_phi_buckets":free_count,"common_phase":counts})
            if q in (16,19,20,21):
                print(corr,q,free_count,{k:v["buckets"] for k,v in counts.items()},file=sys.stderr,flush=True)
        report["screens"][corr] = entries
        best = max(entries,key=lambda row:row["common_phase"]["raw_word"]["words"])
        report["independent_raw_optimum_audit"][corr] = audit_raw_max(out,bounds,best,corr)
    (HERE/"rank-coupled-receipt.json").write_text(json.dumps(report,indent=2)+"\n",encoding="ascii")


if __name__=="__main__":
    if len(sys.argv)==2:
        b=Path(sys.argv[1]).resolve()
        assert b.parent==HERE
        worker(b)
    else:
        assert len(sys.argv)==1
        with TemporaryDirectory(dir=HERE,prefix="rank-coupled-") as b:
            sp.run([sys.executable,"-B",__file__,b],check=True)
