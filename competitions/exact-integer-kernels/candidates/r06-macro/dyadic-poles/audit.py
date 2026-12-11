"""Independent exponent enumeration without sorting the exponents."""
from fractions import Fraction as F
from hashlib import sha256
import json
from math import isqrt
from pathlib import Path

HERE=Path(__file__).resolve().parent


def audit():
    proof=(HERE/"bound.json").read_bytes()
    b=json.loads(proof)
    assert sha256((HERE/"bound.py").read_bytes()).hexdigest()==b["driver_sha256"]
    limit=b["abs_det_limit"]
    odd=[x for x in range(3,50,2) if all(x%q for q in range(3,isqrt(x)+1,2))]
    # For any count k of distinct prime factors, compress the prime labels to
    # the first k, preserving their exponents (do not sort or cap any exponent
    # due to its predecessor). Enumerate all such possibly reordered products.
    layer={1:1}
    count,maximum,smallest=1,1,1
    for p in odd:
        nxt={}
        for n,d in layer.items():
            z=n*p
            k=1
            while z<=limit:
                assert z not in nxt
                v=d*(k+1)
                nxt[z]=v
                if (v,-z)>(maximum,-smallest):
                    maximum,smallest=v,z
                z*=p
                k+=1
        if not nxt:
            break
        count+=len(nxt)
        layer=nxt
    else:
        raise AssertionError("not enough primes")
    assert (maximum,smallest)==(b["odd_divisor_max"],b["smallest_witness_in_search"])
    # At most (d+1) worth of midpoint density can be bought by a piece.
    need=b["literal_pieces_required"]
    assert (need-1)*(maximum+1) < F(1<<25,12) <= need*(maximum+1)
    assert b["four_i16_per_piece_literal_bytes"]==8*need
    w=b["non_dyadic_witness"]
    mid=F(w["exp_positive_midpoint"])
    x=F(w["pullback"])
    L,H=map(F,w["p25_cell"])
    P,Q=map(F,w["interior_values"])
    assert L<P<x<Q<H and mid*x==1 and x.denominator&1
    ans=[(1/u)*(1<<22) for u in (P,Q)]
    assert ans[1]<mid*(1<<22)<ans[0]
    assert [f"{(127<<23)+round(z):08x}" for z in ans]==w["two_RNE_words"]
    return {"bound_sha256":sha256(proof).hexdigest(),
            "driver_sha256":sha256(Path(__file__).read_bytes()).hexdigest(),
            "non_sorted_exponent_products":count,
            "maximum_odd_divisor_count":maximum,"literal_pieces_required":need,
            "non_dyadic_real_witness_verified":True}


if __name__=="__main__":
    r=audit()
    (HERE/"audit.json").write_bytes((json.dumps(r,indent=2)+"\n").encode("ascii"))
    print(r)
