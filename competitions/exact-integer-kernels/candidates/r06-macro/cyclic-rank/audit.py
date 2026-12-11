"""Independent exact phase-bitset audit; also grants quadratic carriers and scale."""

from collections import Counter, defaultdict
import gzip
import json
from math import gcd
import struct
from time import monotonic

import numpy as np

from screen import HERE, sha, save


def difference_ranks(y,k):
    # Use scalar exact differences, independent of the search's NumPy diff.
    buf=[int(v) for v in y]
    for _ in range(k):
        buf=[b-a for a,b in zip(buf,buf[1:])]
    return tuple(buf)


class Word:
    def __init__(self, raw, k):
        self.ref,vals=raw
        self.q=difference_ranks(vals,k)
        self.W=len(vals)
        self.N=len(self.q)
        self.k=k
        assert self.N==self.W-k
        self.valid=(1<<self.W)-1
        self.holes=self.valid ^ ((1<<self.N)-1)
        self.positions={}
        counts=Counter(self.q)
        self.zeros=counts[0]
        self.mag={abs(v) for v in counts if v}
        assert not self.mag or max(self.mag)<128
        for i,v in enumerate(self.q):
            self.positions[v]=self.positions.get(v,self.holes)|(1<<i)
        # Rarest constraints first, then spread them over known positions.
        # This only changes intersection order; every surviving phase must
        # pass all known constraints.
        ordering=sorted(range(self.N),key=lambda i:(counts[self.q[i]],(i*2654435761)&0xffffffff))
        self.forward=[(i,self.q[i]) for i in ordering]
        self.reversed=[(self.N-1-i,self.q[i]) for i in ordering]


def possible(a,b,allow_scale):
    assert a.W==b.W and a.k==b.k
    if abs(a.zeros-b.zeros)>a.k:
        return False
    ratios={(1,1)}
    if allow_scale:
        # At least one nonzero position of b overlaps known a; only
        # a.k positions can fall in a's holes. The ratio is then visible.
        assert b.N-b.zeros>b.k
        ratios=set()
        for x in a.mag:
            for y in b.mag:
                g=gcd(x,y)
                ratios.add((x//g,y//g))
    for num,den in sorted(ratios):
        for d in (num,-num):
            matches={}
            for x in b.positions:
                y,r=divmod(x*d,den)
                matches[x]=a.holes if r else a.positions.get(y,a.holes)
            for seq in (b.forward,b.reversed):
                allowed=a.valid
                for i,x in seq:
                    p=matches[x]
                    allowed&=(p>>i)|((p<<(a.W-i))&a.valid)
                    if not allowed:
                        break
                if allowed:
                    return True
    return False


def raw_rows(packed,report):
    b=gzip.decompress(packed)
    assert sha(packed)==report["raw_file_sha256"] and sha(b)==report["raw_uncompressed_sha256"]
    offset=0
    for case in report["results"]:
        W=case["tile_words"]
        for width,lane,e,w,sh,diff_h,z in case["witnesses"]:
            assert W==width
            assert struct.unpack_from("<IIII",b,offset)==(W,lane,e+127,int(w,16))
            d=b[offset+16:offset+16+W*4]
            assert sha(d)==sh
            y=np.frombuffer(d,dtype="<u4")
            verify2=difference_ranks(y,2)
            assert sha(bytes(v&255 for v in verify2))==diff_h and verify2.count(0)==z
            yield W,([lane,e,w,sh],y)
            offset+=16+W*4
    assert offset==len(b)


def certify_affine(items):
    rows=[Word(t,2) for t in items]
    z=defaultdict(list)
    tested=0
    for b in rows:
        for c in range(max(0,b.zeros-2),b.zeros+3):
            for a in z.get(c,()):
                assert not possible(a,b,False),(a.ref,b.ref)
                tested+=1
        z[b.zeros].append(b)
    return {"witness_rows_replayed":len(rows),"distinct_pairs_certified":len(rows)*(len(rows)-1)//2,
            "pairs_needing_phase_mask_intersection":tested}


def scaled_quadratic(items):
    z=defaultdict(list)
    out=[]
    skipped=fit=tested=0
    for raw in items:
        b=Word(raw,3)
        if b.N-b.zeros<=3:
            # Permit these special rows for free, rather than inferring
            # an amplitude ratio from overlap that might have no nonzero.
            skipped+=1
            continue
        selected=False
        for c in range(max(0,b.zeros-3),b.zeros+4):
            for a in z.get(c,()):
                tested+=1
                if possible(a,b,True):
                    selected=True
                    break
            if selected:
                break
        if selected:
            fit+=1
        else:
            z[b.zeros].append(b); out.append(b.ref)
    assert len(items)==len(out)+skipped+fit
    return {"scope":"subset of already collected rows; grants any nonzero exact rational amplitude per row, not rounded scaling",
            "witness_rows":len(out),"free_rows_with_at_most_three_nonzero_d3":skipped,
            "overlap_possible_not_a_solution":fit,"nontrivial_pairs_examined":tested,
            "one_literal_bit_per_slot_min_bytes":len(out)*len(items[0][1])//8,"witnesses":out}


def main():
    t=monotonic()
    doc=(HERE/"screen.json").read_bytes()
    data=(HERE/"incompatible-ranks.bin.gz").read_bytes()
    buckets=defaultdict(list)
    for W,row in raw_rows(data,json.loads(doc)):
        buckets[W].append(row)
    result={"status":"PASS","scope":"independent cyclic bitset overlap check; no approximate matching",
            "screen_sha256":sha(doc),"rank_witnesses_sha256":sha(data),"designs":{}}
    for W,recs in buckets.items():
        a=certify_affine(recs)
        b=scaled_quadratic(recs)
        result["designs"][W]={"affine_recheck":a,"scaled_quadratic":b}
        print(W,a,{k:v for k,v in b.items() if k!="witnesses"},flush=True)
    result["seconds"]=round(monotonic()-t,3)
    save("audit.json",result)


if __name__=="__main__":
    main()
