"""Fixed quadratic transport; no development/grid data enter the solver."""
from hashlib import sha256
import json
import os
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent/"remainder-jet"
sys.dont_write_bytecode = True
if not __debug__:
    raise RuntimeError("Replay needs Python assertions")
for key in ("TEMP", "TMP", "TMPDIR"):
    os.environ[key] = str(HERE)
sys.path.insert(0, str(PARENT))


def digest(b):
    return sha256(b).hexdigest()


def pin():
    p = {"check.json":"962b9df6facf4f4f0f47a2127355e100496831eb37327d5e7c8624031ec4541f",
         "target.json":"b831fb5a4d28265cae48fd453cf3d968e618fd44d48a0f3346fad9efd0035737",
         "cost.json":"b25e030e63537c785a2c3b59291df58fa1e75ecc29c77a728acc7a0bbf7d85c8"}
    def verify():
        for name, v in p.items():
            assert digest((PARENT/name).read_bytes()) == v, name
    def js(n):
        return json.loads((PARENT/(n+".json")).read_bytes())
    verify()
    assert js("check")["wrong"] == 0 and js("check")["span_calls"] == 6*2**22
    p.update(js("check")["sources"])
    p.update({n+".py":js(n)["driver_sha256"] for n in ("cost","target")})
    p["trace.jsonl.gz"] = js("target")["trace_sha256"]
    verify()
    for n,field in (("design.py","driver"),("rows.bin","table"),("bank.inc","include"),
                    ("FREEZE.md","freeze")):
        p[n] = js("design")[field+"_sha256"]
    verify()
    return p


PINS = pin()
import numpy as np
import design as jet
from check import ARCH, FN

Q = 32768
EXPECTED = "1ca3aaef8071262b3d3d420bb69adeac875f46e270c3fd46fe1ac56e26071557"


def solve(k, head, tail, pins, t0):
    B,L,C,A,D = head
    b,d,f,M = tail
    C1,c = C//Q,C%Q-Q//2
    W = D*Q+d
    w,h = (W+4)//8,(c+4)//8
    K = 8*((3*w+2)//4)
    Lp,bias = L+K,-2048-K//8

    # |Q(S-p)-r0|: max|u^3-3u/4|=1/4, 43 covers the parent's
    # Taylor and quantization budget (even including the cold floors).
    bound4 = 4*(Q//2+abs(c)+abs(b)+abs(f)+43)+abs(W)+abs(4*K-3*W)
    assert bound4 < 12*Q
    n1 = Lp+C1*t0
    n0 = (n1//Q)*t0
    p = B+A*t0+n0//Q
    x = (p+128)%256-128
    j = np.flatnonzero((x>=-3)&(x<3))
    n1,n0,x,t,p = (v[j] for v in (n1,n0,x,t0,p))
    a = x*Q+n0%Q
    z = a+b+((n1%Q-16384-K+((c+((W+f*t//Q)*t//Q))*t//Q))*t//Q)

    # Undo the two carries and verify the integer identity at every constraint.
    m2 = C+D*t
    m1 = L+(m2//Q)*t
    m0 = (m1//Q)*t
    full = m0+b+((m1%Q-16384+((m2%Q-16384+((d+f*t//Q)*t//Q))*t//Q))*t//Q)
    assert np.array_equal(z,x*Q-(n0//Q)*Q+full)
    assert max(abs(z)) < 8*Q
    side = z>=0
    g,r = divmod(k,64)
    terminal = np.flatnonzero((z>=-64)&(z<64))
    assert len(terminal) == len(pins)
    for i,(ix,val,bit,y) in zip(terminal,pins):
        upper = int((p[i]+128)//256)
        exact = jet.exact_sign(g,r,ix)
        assert (ix,val,bit) == (int(j[i]),int(z[i]),int(side[i]))
        assert (M*(2*ix+1)>>15)&1 == bit
        assert upper-1+bit == exact and int(y,16) == jet.BASE[g]+exact
    hot_wrong = side != (x>=0)
    active = (x>=-2)&(x<2)
    assert not np.any(hot_wrong & ~active)

    # Simultaneous lower and upper inequalities on the intercept for all six
    # buckets. Fixed order 0,+1,-1,..., not a search over performance variants.
    for dw in (s for m in range(65) for s in ([0] if not m else [m,-m])):
        v = h+(w+dw)*t//Q
        v = (n1//8)%4096+bias+v*t//Q
        s = a+b+v*t//4096
        if not dw:
            initial = np.flatnonzero((s>=0)!=side)
        lo = max(-32768-b,-int(min(s[side])))
        hi = min(32767-b,-1-int(max(s[~side])))
        if lo<=hi:
            db = max(lo,min(0,hi))
            break
    else:
        raise AssertionError(k)
    assert np.array_equal((s+db>=0),side)
    n1m = abs(Lp)+abs(C1)*Q
    n0m = ((n1m+Q-1)//Q)*Q
    vmax = 2048+abs(K//8)+abs(h)+abs(w+dw)+2
    extent = abs(A)*Q+n0m//Q
    zmax = 3*Q+abs(b+db)+8*vmax
    assert max(n1m,n0m,vmax*Q,zmax,abs(A)*Q)<2**31
    assert 2**31<B-extent<B+extent+128<2**32
    # Exercise both guard edges, the two binding constraints and all repairs.
    witnesses = {int(j[np.argmin(np.where(side,s,2**31))]),
                 int(j[np.argmax(np.where(~side,s,-2**31))])}
    for level in range(-3,3):
        indices = j[x==level]
        witnesses.update([int(indices[0]),int(indices[-1])])
    witnesses.update(map(int,j[initial]))
    counts = [len(j),int(active.sum()),int(sum(hot_wrong & ((x< -1)|(x>=1)))),
              len(initial),len(terminal),int(sum(z==0))]
    bounds = [bound4/4,n1m,n0m,vmax*Q,zmax]
    row = dict(counts=counts,interval=[lo,hi],db=db,dw=dw,probe=sorted(witnesses))
    return (B,Lp,A,C1),(b+db,w+dw,h,bias),row,bounds,int(min(abs(z[~active])))


def synthesize():
    design = json.loads((PARENT/"design.json").read_bytes())
    raw = (PARENT/"rows.bin").read_bytes()
    H = struct.iter_unpack("<Iiihh",raw[:5120])
    T = struct.iter_unpack("<hhhH",raw[5120:])
    t = np.arange(-Q,Q,dtype=np.int64)
    data = [solve(k,h,v,r["terminal"],t) for k,(h,v,r) in
            enumerate(zip(H,T,design["rows"],strict=True))]
    heads,tails,rows,bounds,margins = zip(*data)
    image = b"".join(struct.pack("<Iihh",*v) for v in heads)
    image += b"".join(struct.pack("<hhhh",*v) for v in tails)
    assert len(image)==6400 and digest(image)==EXPECTED
    def table(n,values):
        return (f"static const struct qt_{n} qt_{n}s[320] = {{\n"+
                "".join("  {"+", ".join(map(str,r))+"},\n" for r in values)+"};\n")
    bank = (table("head",heads)+table("tail",tails)).encode("ascii")
    def total(rr):
        return list(map(sum,zip(*(v["counts"] for v in rr))))
    summary = {"rows_sha256":digest(image),"bank_sha256":digest(bank),"numpy":np.__version__,
               "fields":"guard3 guard2 wrong_guard1 wrong_unadjusted terminal z_zero",
               "distinct":total(rows),"by_chart":{n:total(rows[64*i:64*i+64])
                                                 for i,n in enumerate(jet.NAMES)},
               "adjusted_rows":sum(bool(r["db"] or r["dw"]) for r in rows),
               "max_bound_excl_r0_n1_n0_cold_product_z":list(map(max,zip(*bounds))),
               "min_edge_abs_z":min(margins),"rows":rows}
    assert summary["distinct"] == [491750,327890,2024,37,333,2]
    return image,bank,summary
