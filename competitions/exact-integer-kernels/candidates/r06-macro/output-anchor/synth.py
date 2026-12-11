"""Choose fixed output prefixes analytically, without exact-c/development inputs."""
from bisect import bisect_right
from decimal import Decimal, Inexact, localcontext
from fractions import Fraction as F
import gzip
import json
import struct

from common import HERE,t,SHA,hx,in_domain,key,raw,SIGN,LO,HI,Q,B,E,PLO,PHI,LN,M,STEP
from emit import outputs


def value(w):
    e = (w>>23)&255
    man = (w&0x7fffff) | (1<<23 if e else 0)
    assert e<255
    return (-1 if w&SIGN else 1)*man*F(2)**(max(1,e)-150)


def log_box(y):
    with localcontext(prec=72) as ctx:
        d = Decimal(y.numerator)/Decimal(y.denominator)
        assert F(d)==y and not ctx.flags[Inexact]
        l = d.ln()
        if y==1:
            return F(0),F(0)
        return F(l.next_minus()),F(l.next_plus())


def bound2():
    return log_box(F(2))


def fixed_math(l2):
    assert round(Q*l2[0])==round(Q*l2[1])==LN
    at_most = 12*max(abs(Q*v-LN) for v in l2)+F(1,2)
    assert at_most < 2
    cap = F(1,B)+F(4,Q)
    short_square_loss = 63*cap + 1 + Q*cap**3/(6*(1-cap))
    assert short_square_loss < 2
    upper_excess = 2 + F(4)/(1-cap)
    assert upper_excess < 7 and (2*B-1)*upper_excess<E
    assert ((Q//B+4)>>6)**2<M and Q+E+STEP//2<M
    return {"anchor_quantization_ticks_upper":str(at_most),
            "short_square_deficit_ticks_upper":str(short_square_loss),
            "one_sided_approximation_excess_before_anchor_product_ticks":str(upper_excess)}


def first_key(a,b):
    if a==b==0:
        return key(SIGN)
    k = key(struct.unpack("<I",struct.pack("<f",float((a+b)/2)))[0])
    if value(raw(k))<=a:
        k+=1
    assert value(raw(k-1))<a<=b<value(raw(k))
    return k


def gen():
    ref = [log_box(F(B+j,B)) for j in range(B)]
    l2 = bound2()
    proofs = fixed_math(l2)
    logs = [round(Q*a) for a,b in ref]
    assert all(round(Q*b)==ra for (a,b),ra in zip(ref,logs))
    cuts = []
    for p in range(PLO,PHI+1):
        n,j = divmod(p,B)
        n -= 127
        a,b = ref[j]
        lo,hi = sorted(n*bound for bound in l2)
        cuts.append(first_key(lo+a,hi+b))
    assert all(a<b for a,b in zip(cuts,cuts[1:]))
    assert cuts[0] < key((HI-1)|SIGN) < key(HI-1) < cuts[-1]
    return logs,cuts,proofs


def load():
    r = (HERE/"synth.json").read_bytes()
    m = json.loads(r)
    for f,z in (m["source_sha256"]|m["generated_sha256"]).items():
        assert SHA((HERE/f).read_bytes())==z,f
    gz = (HERE/"inverse-prefix-u32le.gz").read_bytes()
    assert SHA(gz)==m["cuts"]["gzip_sha256"]
    data = gzip.decompress(gz)
    assert SHA(data)==m["cuts"]["raw_sha256"] and len(data)==4*(PHI-PLO+1)
    return m,struct.unpack(f"<{PHI-PLO+1}I",data),SHA(r)


def pref(w,cuts):
    if not in_domain(w):
        return 0
    p = PLO+bisect_right(cuts,key(w))-1
    assert PLO<=p<PHI
    return p


def main():
    start = t.stamp()
    logs,cuts,proof = gen()
    targets = {k:v.encode("ascii") for k,v in outputs(logs).items()}
    for f,v in targets.items():
        (HERE/f).write_bytes(v)
    data = struct.pack(f"<{len(cuts)}I",*cuts)
    gz = gzip.compress(data,mtime=0)
    (HERE/"inverse-prefix-u32le.gz").write_bytes(gz)
    r = {"start":start,"end":t.stamp(),"domain_magnitudes":[hx(LO),hx(HI)],
         "k_input_scale":31,"prefix_bits":10,"n_bounds":[-12,11],"prefix_range_including_top_sentinel":[PLO,PHI],
         "guard_ticks":E,"local_rank_step":STEP,"table_bytes":len(logs)*4,
         "n_log":LN,"math":proof,
         "source_sha256":{f:SHA((HERE/f).read_bytes()) for f in ("common.py","emit.py","synth.py")},
         "generated_sha256":{f:SHA(v) for f,v in targets.items()},
         "cuts":{"entries":len(cuts),"u32le_midpoint_order_convention":"first input >= true inverse, "
                    "ordered as ~(w) for negative and w|SIGN for positive; zero j=0 uses -0",
                 "raw_sha256":SHA(data),"gzip_sha256":SHA(gz),"runtime_table":False}}
    (HERE/"synth.json").write_bytes((json.dumps(r,indent=2)+"\n").encode("ascii"))
    print(len(logs),len(cuts),r["start"],r["end"])


if __name__ == "__main__":
    main()
