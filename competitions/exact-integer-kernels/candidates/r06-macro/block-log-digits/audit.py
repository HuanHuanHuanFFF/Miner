"""Independent rational checks of the guard failures and packed cutoff edge."""
from fractions import Fraction as F
from pathlib import Path
import hashlib
import json

HERE=Path(__file__).resolve().parent
Q=1<<31


def f32(w):
    m=(w&0x7fffff)|(1<<23)
    x=m*F(2)**(((w>>23)&255)-150)
    return -x if w>>31 else x


def exp_interval(x):
    u=abs(x)
    assert 0<u<16
    t=z=F(1)
    for j in range(1,97):
        t=t*u/j
        z+=t
    h=z+(t*u/97)/(1-u/98)
    return (z,h) if x>0 else (1/h,1/z)


def ln_interval(x):
    z=(x-1)/(x+1)
    assert 0<z<=F(1,3)
    t=z
    s=F(0)
    n=48
    for j in range(n):
        s+=2*t/(2*j+1)
        t*=z*z
    return s,s+2*t/((2*n+1)*(1-z*z))


def round32(x):
    e=x.numerator.bit_length()-x.denominator.bit_length()
    b=F(2)**e
    if b>x:
        e-=1
        b/=2
    assert b<=x<2*b
    return ((e+126)<<23)+round(x/b*(1<<23))


def ceil(x):
    return -((-x)//1)


def exact(w):
    l,h=exp_interval(f32(w))
    a,b=round32(l),round32(h)
    assert a==b
    return a


def main():
    src=HERE/"receipt.json"
    j=json.loads(src.read_bytes())
    w=j["witness"]
    a,b=w["reduction"],w["unguarded"]
    assert exact(int(a["w"],16))==int(a["signature"],16)
    assert exact(int(b["w"],16))==int(b["exact"],16)!=int(b["wrong"],16)
    # The binary32 neighbor just above ln(2) rounds exp to 2 but is
    # deliberately refused by the one-multiply quotient estimate.
    _,upper=ln_interval(F(2))
    assert f32(int(a["w"],16))>upper
    ylo,yhi=ln_interval(1+F(1,1<<14))
    cut0,cut8=ceil(Q*ylo),8*ceil(Q*ylo/8)
    assert ceil(Q*yhi)==cut0 and 8*ceil(Q*yhi/8)==cut8
    assert cut0==131069 and cut8==131072
    r=cut0
    assert F(r,Q)>yhi and r<cut8
    result={"status":"PASS","receipt_sha256":hashlib.sha256(src.read_bytes()).hexdigest(),
           "engine":"96 exact rational exp terms / 48 atanh-log terms with proved geometric tails",
           "reduction_above_ln2":a,"unguarded_wrong_word":b,
           "quantization_edge":{"r_Q31":r,"true_Q31_cut":cut0,"packed_Q31_cut":cut8,"chosen_digit":0,
                                "explanation":"can deliberately leave a positive remainder just over lambda_14"},
           "cap":"For q=max, the packed lookahead is sentinel 0; rem<Delta so the single compare never increments q."}
    t=json.dumps(result,indent=2)+"\n"
    (HERE/"audit.json").write_text(t,encoding="ascii")
    print(t,end="")


if __name__=="__main__":
    main()
