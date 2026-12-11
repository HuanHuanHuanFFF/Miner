"""Rational recheck of Q32 obstruction, without loading exact-c or Decimal."""
from fractions import Fraction as F
from pathlib import Path
import hashlib
import json

HERE=Path(__file__).resolve().parent
Q=1<<32


def f32(w):
    m=(w&0x7fffff)|(1<<23)
    return m*F(2)**((w>>23)-150)


def round32(u):
    e=u.numerator.bit_length()-u.denominator.bit_length()
    b=F(2)**e
    if b>u:
        e-=1
        b/=2
    assert b<=u<2*b
    return ((e+126)<<23)+round(u/b*(1<<23))


def ep(u):
    assert 0<u<8
    z=t=F(1)
    for n in range(1,65):
        t=t*u/n
        z+=t
    return z,z+(t*u/65)/(1-u/66)


def output(z):
    a,b=ep(2*z)
    h={"tm":((a-1)/(a+1),(b-1)/(b+1)),
       "sp":(a/(a+1),b/(b+1)),
       "sm":(1/(b+1),1/(a+1))}
    out={}
    for k,(u,v) in h.items():
        p,q=round32(u),round32(v)
        assert p==q
        out[k]=p
    return out


def rne_bin(o):
    u=f32(o)
    return (u+f32(o-1))/2,(u+f32(o+1))/2


def cert(name,w):
    y=f32(int(w["y_word"],16))
    out=output(y)
    assert all(out[k]==int(v,16) for k,v in w["outputs"].items())
    low,high=rne_bin(out["sm"])
    a,b=1-2*high,1-2*low
    if name=="joint/Q32":
        u,v=rne_bin(out["sp"])
        s,t=rne_bin(out["tm"])
        a,b=max(a,2*u-1,s),min(b,2*v-1,t)
    l,h=-( (-a*Q/y)//1), (b*Q/y)//1
    assert [l,h]==w["coefficient_integer_inclusive"] and l>h
    return dict(word=w["y_word"],outputs={k:hex(v) for k,v in out.items()},
                closed_T=[str(a),str(b)], coefficient_lower=l,coefficient_upper=h)


def main():
    root=HERE/"receipt.json"
    j=json.loads(root.read_bytes())["representability"]["no_coefficient_witness"]
    r={t:cert(t,j[t]) for t in ("joint/Q32","sm/Q32")}
    seq=(0x3f000000,0x3f400000,0x3f800000,0x3fffffff,0x40000000,0x407fffff)
    edges={hex(w):{k:hex(z) for k,z in output(f32(w)).items()} for w in seq}
    assert edges["0x3f000000"]["tm"]<"0x3f000000"
    assert edges["0x3f400000"]["tm"]>"0x3f000000"
    d=dict(status="PASS",receipt_sha256=hashlib.sha256(root.read_bytes()).hexdigest(),
           engine="64 rational Taylor terms plus geometric tail and exact ties-even",
           rational_counterexamples=r,output_binade_edges=edges)
    text=json.dumps(d,indent=2)+"\n"
    (HERE/"audit.json").write_text(text,encoding="ascii")
    print(text,end="")


if __name__=="__main__":
    main()
