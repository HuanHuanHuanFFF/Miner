"""Recheck the two failing unguarded words with only integer rational math."""
from fractions import Fraction as F
from pathlib import Path
import hashlib
import json

HERE=Path(__file__).resolve().parent
Q31=1<<31


def exp_range(z):
    assert 0 < z < 16
    a=s=F(1)
    for j in range(1,97):
        a=a*z/j
        s+=a
    return s,s+(a*z/97)/(1-z/98)


def main():
    v=HERE/"check.json"
    report=json.loads(v.read_bytes())
    result={}
    for tile,row in report["guard_counterexamples"].items():
        z0=int(row["z"],16)
        z=F((z0&0x7fffff)|(1<<23))*F(2)**((z0>>23)-150)
        a,b=exp_range(z)
        # The receipt's named witnesses are both positive sigmoid.
        assert row["fn"]==0 and z0==int(row["w"],16)
        lo,hi=F(1<<24)/(1+b),F(1<<24)/(1+a)
        n,m=round(lo),round(hi)
        assert m==n
        want=0x3f800000-n
        assert want==int(row["exact_c"],16)
        assert want!=int(row["without_guard"],16)
        result[tile]={**row,"independent_rank":n,
                      "rank_interval_Q31_floor_ceil":[int(lo*128),-((-hi*128)//1)]}
    out={"status":"PASS","check_sha256":hashlib.sha256(v.read_bytes()).hexdigest(),
         "arithmetic":"96 exact rational Taylor terms, geometric upper tail, monotone transform and RNE",
         "counterexamples":result}
    text=json.dumps(out,indent=2)+"\n"
    (HERE/"audit-boundaries.json").write_text(text,encoding="ascii")
    print(text,end="")


if __name__=="__main__":
    main()
