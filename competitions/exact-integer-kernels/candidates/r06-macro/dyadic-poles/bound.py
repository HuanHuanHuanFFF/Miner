"""Find the exact maximum odd-divisor count needed in the pole obstruction.

No search over chart coefficients, actual evaluation plans, or scoring inputs.
"""

from fractions import Fraction as F
from hashlib import sha256
import json
from math import ceil
from pathlib import Path

HERE=Path(__file__).resolve().parent
LIMIT=1<<31
ODD=(3,5,7,11,13,17,19,23,29,31,37)


def maximum():
    # For sorted exponents a_i, the smallest odd integer realizing this
    # multiset of nonzero exponents uses the first primes, descending powers.
    # Any integer with more primes exceeds LIMIT. Record the complete bounded
    # enumeration, not just a search for a large-divisor example.
    p=1
    for q in ODD:
        p*=q
    assert p>LIMIT
    best=(1,1,())
    all_nodes=[]
    def dfs(n,v,exps,next_max):
        nonlocal best
        all_nodes.append((n,v,exps))
        if (v,-n)>(best[0],-best[1]):
            best=(v,n,exps)
        p=ODD[len(exps)]
        for k in range(1,next_max+1):
            n*=p
            if n>LIMIT:
                break
            dfs(n,v*(k+1),(*exps,k),k)
    dfs(1,1,(),LIMIT.bit_length()-1)
    # Independent sieve over the exponent vectors of the factored maximizer
    # (each tuple corresponds to a different divisor, including 1).
    from itertools import product
    d,n,e=best
    divisors=set()
    for row in product(*(range(a+1) for a in e)):
        q=1
        for p,k in zip(ODD,row):
            q*=p**k
        assert n%q==0 and q not in divisors
        divisors.add(q)
    assert len(divisors)==d
    return best,all_nodes


def check_witness():
    # With chart A=q, pick the first ordinary exp+ midpoint above 3.
    # The p25 cell containing its pullback really has two interior values
    # whose exp+ outputs differ. These are real state values, NOT raw z's.
    y=3+F(1,1<<23)
    a=1/y
    assert a.denominator%2==1 and a.denominator>1
    H=F(1,1<<26)
    L=H*(a//H)
    assert F(1,4)<L<a<L+H<F(1,3)
    r,s=(L+a)/2,(a+L+H)/2
    u,v=round((1/r)*(1<<22)),round((1/s)*(1<<22))
    assert u==v+1
    return {"exp_positive_midpoint":str(y),"pullback":str(a),
            "p25_cell":[str(L),str(L+H)],"interior_values":[str(r),str(s)],
            "two_RNE_words":[f"{(127<<23)+i:08x}" for i in (u,v)]}


def main():
    (d,n,e),nodes=maximum()
    length=F(1,3)-F(1,4)
    density_minus=1<<25
    density_plus_min=9*(1<<22)
    assert density_plus_min>density_minus
    # Finitely many contiguous open chart pieces. Free exact chart switches
    # at piece boundaries, so each piece gets a -1 counting slack.
    need=ceil(length*density_minus/(d+1))
    bytes_direct=8*need
    assert bytes_direct>8192
    r={"scope":"A flag-free endpoint selector on every real cell, with short rational chart coefficients and literal records. Not a lower bound for natural binary32 only, arithmetic fallback or generated graphs.",
       "coefficient_absolute_limit":32768,"abs_det_limit":LIMIT,
       "odd_divisor_max":d,"smallest_witness_in_search":n,"prime_exponents":dict(zip(ODD,e)),
       "exponent_enumeration_nodes":len(nodes),
       "enumeration_sha256":sha256(json.dumps(nodes,separators=(",",":")).encode()).hexdigest(),
       "q_subdomain":["1/4","1/3"],"minus_midpoint_density":density_minus,
       "plus_midpoint_density_lower":density_plus_min,
       "literal_pieces_required":need,"four_i16_per_piece_literal_bytes":bytes_direct,
       "non_dyadic_witness":check_witness(),"driver_sha256":sha256(Path(__file__).read_bytes()).hexdigest()}
    (HERE/"bound.json").write_bytes((json.dumps(r,indent=2)+"\n").encode("ascii"))
    print(r)


if __name__=="__main__":
    main()
