"""Freeze one direct q/T layout and bound the actual fixed-point producer."""
from decimal import Decimal, localcontext
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import struct

HERE=Path(__file__).resolve().parent
LO, HI = 0x3d000000,0x41000000
Q=1<<30
H=F(1,128)
R=6
BASE=(-7,-6,-5,-4,-3,-3,-6,-12)
NAMES=("exp-","exp+","sigmoid-","sigmoid+","tanh")
SIGN=1<<31


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def store(path,d):
    path.write_bytes((json.dumps(d,indent=2)+"\n").encode("ascii"))


def dy(k):
    return F(2)**k


def ebin(v):
    k=v.numerator.bit_length()-v.denominator.bit_length()
    return k-int(v<dy(k))


def val(w):
    return ((w&0x7fffff)|1<<23)*dy((w>>23)-150)


def qb(x):
    with localcontext(prec=82):
        t=Decimal(x.numerator)/Decimal(x.denominator)
        assert F(t)==x
        h=(-t).exp()
        return F(h.next_minus()),F(h.next_plus())


def ab(x,chart):
    l,h=qb(x)
    if chart:
        return (1-h)/(1+h),(1-l)/(1+l)
    return l,h


def seam():
    lo,hi=LO,HI
    while lo<hi:
        m=(lo+hi)//2
        l,h=qb(val(m))
        g=lambda q:q*q+2*q-1
        if g(l)>0:
            lo=m+1
        else:
            assert g(h)<0
            hi=m
    assert lo==0x3f61a1b4
    a=F(5,12)-dy(-26)
    assert a*a+2*a-1>0
    return lo


def exponent_packing(cut):
    rows=[]
    for i,base in enumerate(BASE):
        m,n=LO+(i<<23),LO+((i+1)<<23)
        a,b=val(m),val(n)
        if n<=cut:
            lo,hi=ab(a,1)[0],ab(b,1)[1]
        elif m>=cut:
            lo,hi=ab(b,0)[0],ab(a,0)[1]
        else:
            lo=min(ab(a,1)[0],ab(b,0)[0])
            hi=F(5,12)
        assert dy(base)<lo<=hi<dy(base+7)
        rows.append([i-5,base,ebin(lo),ebin(hi)])
    # As a true denominator varies across q/T charts, one step changes
    # each nonlinear projection by < its minimum encountered spacing.
    # Exact expressions and treatment of the power-of-two seam in README.
    assert F(1,4)/(1-F(5,12))**2==F(36,49)<1
    assert (1-F(5,12))/(1+F(5,12))>F(1,4)
    return rows


def make_row(i,chart):
    x=F(2*i+1,128)
    a,b=ab(x,chart)
    e=ebin(a)
    assert e==ebin(b)
    sc=dy(30-e)
    # T derivatives are polynomials in T. Negative odd signs are encoded
    # in magnitude for c1 and two's-complement fields for c2/c3.
    def fs(t):
        if not chart:
            return t,t*H,t*H**2/2,-t*H**3/6
        d=(1-t*t)/2
        return t,d*H,-t*d*H**2/2,d*(3*t*t-1)*H**3/12

    # Monotonicity of each coefficient on the used T range [0,1/2].
    a0,a1,a2,a3=(round(t*sc) for t in fs(a))
    assert (a0,a1,a2,a3)==tuple(round(t*sc) for t in fs(b))
    al,ar=ab(x-H,chart),ab(x+H,chart)
    bot,top=min(al[0],ar[0]),max(al[1],ar[1])
    assert Q/2 < bot*sc-2*R and top*sc+2*R < 3*Q  # actual y ± R after evaluation error < R
    assert top*sc*H**4/24+5<R
    assert Q<=a0<2*Q and 0<=e+12<16 and 0<a1<1<<28
    assert -(1<<17)<=a2<1<<17 and -(1<<13)<=a3<1<<13
    # Partial Horner signed intermediates before the final unsigned add.
    assert a1+abs(a2)+abs(a3)+3<1<<30
    return (a0,((e+12)<<28)|a1,((a2&0x3ffff)<<14)|(a3&0x3fff))


def recip():
    data=[]
    for j in range(128):
        a,b=F(128+j,128),F(129+j,128)
        v=round((1<<15)/((a+b)/2))
        assert 0<v<1<<16
        assert max(abs(1-w*v/(1<<15)) for w in (a,b))<F(1,250)
        data.append(v)
    # V=floor(D*2^(31-de))/2^31, X likewise for N-D. If z is
    # Q31 reciprocal, t truncates V*z in Q30 and the update in Q31.
    # z<2, V<2 so two truncations contribute <6*2^-30 to the residual.
    err=F(1,250)
    stages=[]
    for _ in range(2):
        err=err*err+6*dy(-30)
        stages.append(err)
    # X<=V, use the relative residual and |X* - X|, |V*-V|<2^-31.
    # K0 rounded on this estimate is <.5+1/16 from the exact rank.
    size=(err+2*dy(-31))*dy(23)
    assert size<F(1,16)
    return data,[str(t) for t in stages],str(size)


def bank():
    cut=seam()
    j=(64*val(cut))//1
    assert j==56 and (64*val(cut-1))//1==j
    # Rows 2..56 use T, rows 56..511 use q. Only the seam row is doubled.
    rows=[make_row(i,1) for i in range(2,j+1)]+[make_row(i,0) for i in range(j,512)]
    assert len(rows)==511
    r,bounds,kerr=recip()
    return rows,r,{"cut_raw":f"{cut:08x}","split_row":j,"conditional_exponent_ranges":exponent_packing(cut),
                   "radius_Q30":R,"reciprocal_residual_after_each_update":bounds,
                   "unrounded_candidate_error_ULP":kerr,"row_bytes":len(rows)*12,"seed_bytes":len(r)*2,
                   "near_power_endpoint_inward_not_RNE_tie":True}


def initializer(rows,r):
    return ("static const uint32_t rows[511][3] = {\n"+
        "".join("    {"+", ".join(f"0x{v:08x}u" for v in t)+"},\n" for t in rows)+
        "};\nstatic const uint16_t recip[128] = {\n"+
        "".join("    "+", ".join(f"{v}u" for v in r[i:i+8])+",\n" for i in range(0,128,8))+"};\n").encode("ascii")


def read_bank():
    d=json.loads((HERE/"proof.json").read_bytes())
    assert d["proof_sha256"]==digest(Path(__file__))
    assert d["table_sha256"]==digest(HERE/"rows.u32le")
    assert d["c_initializer_sha256"]==digest(HERE/"bank.inc")
    t=struct.unpack("<1533I128H",(HERE/"rows.u32le").read_bytes())
    assert initializer([t[i:i+3] for i in range(0,1533,3)],t[1533:])==(HERE/"bank.inc").read_bytes()
    return t


if __name__=="__main__":
    rows,r,d=bank()
    (HERE/"rows.u32le").write_bytes(b"".join(struct.pack("<3I",*v) for v in rows)+struct.pack("<128H",*r))
    (HERE/"bank.inc").write_bytes(initializer(rows,r))
    d.update(proof_sha256=digest(Path(__file__)),table_sha256=digest(HERE/"rows.u32le"),
             c_initializer_sha256=digest(HERE/"bank.inc"))
    store(HERE/"proof.json",d)
    read_bank()
    print(d)
