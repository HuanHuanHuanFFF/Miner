"""Independent rational check of the named failed/successful boundary words."""
from fractions import Fraction as F
from pathlib import Path
import hashlib
import json

HERE=Path(__file__).resolve().parent


def f32(w):
    exp=((w>>23)&255)-127
    mant=(w&0x7fffff)+(1<<23)
    assert -126<=exp<=127
    v=mant*F(2)**(exp-23)
    return -v if w>>31 else v


def exp_bounds(x):
    a=abs(x)
    assert a<1
    term=s=F(1)
    for j in range(1,25):
        term=term*a/j
        s+=term
    t=s+(term*a/25)/(1-a/26)
    return (s,t) if x>=0 else (1/t,1/s)


def rounded(y):
    if y<0:
        return rounded(-y)|(1<<31)
    e=y.numerator.bit_length()-y.denominator.bit_length()
    b=F(2)**e
    if y<b:
        e-=1
        b/=2
    assert b <= y < 2*b
    return ((e+126)<<23)+round(y/b*(1<<23))


def certify(fn,w):
    x=f32(w)
    lo,hi=exp_bounds(2*x if fn=="tanh" else x)
    if fn=="tanh":
        lo,hi=(lo-1)/(lo+1),(hi-1)/(hi+1)
    if fn=="sigmoid":
        lo,hi=lo/(1+lo),hi/(1+hi)
    a,b=rounded(lo),rounded(hi)
    assert a==b,(fn,w,a,b)
    return a


def main():
    p=HERE/"verify.json"
    r=json.loads(p.read_bytes())
    v=r["witness"]
    results=[]
    for f in ("exp","sigmoid","tanh"):
        w=int(v[f]["w"],16)
        y=certify(f,w)
        assert hex(y)==v[f]["reference"]
        results.append([f,hex(w),"handoff",hex(y)])
    for w,g,y in v["fixed_tanh_e_minus6_seam"]:
        w,g,y=(int(z,16) for z in (w,g,y))
        z=certify("tanh",w)
        assert z==y and (not g or g==z)
        assert certify("tanh",w|0x80000000)==z|0x80000000
        results.append(["tanh",hex(w),hex(g) if g else "handoff",hex(z)])
    out={"status":"PASS","verification_sha256":hashlib.sha256(p.read_bytes()).hexdigest(),
         "engine":"24 exact rational Taylor terms plus positive geometric tail, monotone rational maps and exact ties-even",
         "verified":results}
    text=json.dumps(out,indent=2)+"\n"
    (HERE/"boundary.json").write_text(text,encoding="ascii")
    print(text,end="")


if __name__=="__main__":
    main()
