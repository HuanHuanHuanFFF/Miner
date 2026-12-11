"""Check binary32 packing and give a discrete test of the two-product relaxation."""

from fractions import Fraction as F
import gzip
import json
from math import comb
from pathlib import Path

from design import ERR, HERE, Q, save, sha


def nearest_float_word(y):
    assert F(1,2)<y<2
    if y<1:
        return (125<<23)+round(y*(1<<24))
    return (126<<23)+round(y*(1<<23))


def independent_pack():
    # Exact real bounds at the most delicate split, and phase residues
    # in both charts well away from it. Use quarter ticks inside either
    # endpoint; there are no binary32 midpoints at nonintegral Q31 ticks.
    ct,ok,seam=0,0,0
    for anchor in (3*Q//4,Q,5*Q//4):
        for y in range(anchor-1024,anchor+1025):
            j=7+(y>=Q)
            H=1<<(j-1)
            x=y+H
            ans=(127<<23)-(1<<(31-j))+(x>>j)
            hit=((x-ERR)&((1<<j)-1)) < (1<<j)-2*ERR
            q0=F(y-ERR,Q)+F(1,4*Q)
            q1=F(y+ERR,Q)-F(1,4*Q)
            ct+=1
            if hit:
                assert nearest_float_word(q0)==ans==nearest_float_word(q1)
                ok+=1
                seam+=int(q0<1<q1)
    assert seam>0
    return {"exact_rational_cells":ct,"guard_accepted":ok,"accepted_crossing_1":seam}


def two_products_veto():
    # These are six signed natural binary32 words with actual reduction n=0.
    # No input/index branching and exactly affine operations other than
    # up to two products of input-dependent real quantities gives degree <=4.
    dx=F(1,8)
    lower=(1-F(5,16))*dx**5
    rounding_width_sum=(2**5)*F(1,1<<23)
    uniform_error_limit=F(ERR,Q)
    assert lower>rounding_width_sum
    assert lower/32>uniform_error_limit
    return {"h":str(dx),"weights":[(-1)**(5-i)*comb(5,i) for i in range(6)],
            "natural_r":[str(F(-5,16)+i*dx) for i in range(6)],
            "raw_inputs":["bea00000","be400000","bd800000","3d800000","3e400000","3ea00000"],
            "strict_lower_fifth_difference_exp":str(lower),
            "maximum_fifth_difference_same_RNE_words":str(rounding_width_sum),
            "minimum_uniform_absolute_approximation_error":str(lower/32),
            "not_a_bound_for":"truncating or wrapped integer circuits, alternate centered maps, branching, or partial acceptance"}


def main():
    d, m, v, c=(HERE/n for n in ("design.json","emit.json","check.json","cost.json"))
    e,t,a=(json.loads(p.read_bytes()) for p in (m,v,c))
    assert e["design_sha256"]==sha(d.read_bytes()) and t["emit_sha256"]==sha(m.read_bytes())
    assert a["target_check_sha256"]==sha(v.read_bytes())
    gz=(HERE/"target.jsonl.gz").read_bytes()
    assert sha(gz)==t["target"]["gzip_sha256"]
    un=gzip.decompress(gz)
    assert sha(un)==t["target"]["raw_sha256"]
    assert len(un.splitlines())==t["target"]["raw_exp_replays"]
    out={"source_sha256":sha(Path(__file__).read_bytes()),"check_sha256":sha(v.read_bytes()),
         "cost_sha256":sha(c.read_bytes()),"packing":independent_pack(),
         "two_real_products_no_branch_veto":two_products_veto(),"status":"PASS"}
    save("audit.json",out)
    print(out["packing"],out["two_real_products_no_branch_veto"])


if __name__=="__main__":
    main()
