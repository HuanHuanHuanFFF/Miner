"""Exactly synthesize the numerator of a rounded rank in a fixed integer quotient."""

from collections import Counter
from decimal import Decimal as D, localcontext
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import struct
from time import monotonic

import numpy as np

HERE = Path(__file__).resolve().parent
REF = HERE.parent/"cyclic-rank/screen.py"
PIN = "7dd85b1d6f4a59a6ceb736cca2357e5fe67bd06872cff48a14f7481ec3c37b96"
MASK = (1<<32)-1
FINE, WIDE = 1<<13, 1<<17
NAMES = ("exp+","exp-","sigmoid+","sigmoid-","tanh_abs")
spec = importlib.util.spec_from_file_location("quotient_reference",REF)
cyc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cyc)


def sha(b):
    return sha256(b).hexdigest()


def save(n,rows):
    (HERE/n).write_bytes((json.dumps(rows,indent=2)+"\n").encode("ascii"))


def gamma_bits(f,w,eout,carrier,S):
    """Only fixes the denominator candidate; proof uses the integer constraints."""
    with localcontext() as ctx:
        ctx.prec = 80
        h = D(2)**((w>>23)-150)
        x = ((w&0x7fffff)+0x800000)*h
        if f <= 1:
            y = x.exp() if f==0 else (-x).exp()
            derivative, factor = y, (-1 if f else 1)
        elif f<=3:
            s = 1/(1+(-x).exp())
            derivative, factor = s*(1-s), 1-2*s
        else:
            s = 2/(1+(-2*x).exp())-1
            derivative, factor = 1-s*s, -2*s
        d1 = derivative*h*D(2)**(23-eout)
        if d1<=carrier:
            return None
        gamma = -d1*factor*h/(2*(d1-carrier))
        return int(round(abs(gamma)*S*65536)), int(gamma<0)


def fit(L,H,t):
    """Integer-convex feasibility; returns either exact A,B or active halfspaces."""
    hi = (int(H[-1])-int(L[0]))//int(t[-1])
    lo = max(0,-((int(H[0])-int(L[-1]))//int(t[-1])))
    base_limits=[lo,hi]
    if lo>hi:
        return None, {"endpoint_slope_limits":base_limits}

    def evaluate(b):
        a,z = L-b*t,H-b*t
        i,j=int(a.argmax()),int(z.argmin())
        return int(a[i]-z[j]),int(a[i]),i,j

    left,right=lo,hi
    while left<right:
        c=(left+right)//2
        if evaluate(c)[0]<=evaluate(c+1)[0]:
            right=c
        else:
            left=c+1
    gap,a,i,j=evaluate(left)
    if gap<=0:
        n = a+left*t
        assert np.all((L<=n)&(n<=H))
        return (a,left), None
    # An active positive gap cuts off at least one side of the integer minimum.
    # A second active constraint at a neighbor covers any other side.
    conditions=[]
    for b in (left-1,left,left+1):
        if not base_limits[0]<=b<=base_limits[1]:
            continue
        g,_a,i,j=evaluate(b)
        assert g>=gap
        rhs=int(L[i]-H[j])
        d=i-j
        conditions.append([i,j,d,rhs])
        if d>0:
            lo=max(lo,-((-rhs)//d))
        elif d<0:
            hi=min(hi,rhs//d)
        elif rhs>0:
            lo=hi+1
    assert lo>hi
    return None, {"endpoint_slope_limits":base_limits,"slope_halfspaces_i_j_d_rhs":conditions}


def output_words(fun, lane, start, width):
    a=np.empty(width,dtype="<u4")
    fun(lane,start,width,a.ctypes.data_as(cyc.ct.POINTER(cyc.WORD)))
    return a


def one(lane, w, y):
    W=len(y)
    orient=-1 if lane in (1,3) else 1
    r=orient*(y.astype(np.int64)-int(y[0]))
    t=np.arange(W,dtype=np.int64)
    lo,hi=(int(y.min())>>23)-127,(int(y.max())>>23)-127
    z={"lane":NAMES[lane],"lane_index":lane,"start":f"{w:08x}",
       "output_stream_sha256":sha(y.tobytes()),"integer_rank_span":int(r[-1]),
       "y0":int(y[0])}
    if lo!=hi:
        return z|{"status":"chart_seam"}
    m=int(np.diff(r).min())
    assert 0<=m<=8
    q=r-m*t
    assert int(q.min())==0 and int(q.max())==q[-1]
    k=min(30,(MASK//(int(q[-1])+2)).bit_length()-1)
    C=1<<k
    z|={"carrier":m,"residual_rank_span":int(q[-1]),"divisor_log2":k}
    pair=gamma_bits(lane,w,lo,m,C)
    if pair is None:
        return z|{"status":"zero_local_residual_derivative"}
    dcoef,minus=pair
    z|={"divisor_ramp_coefficient":dcoef,"subtract_ramp":minus}
    if (W-1)*dcoef>MASK:
        return z|{"status":"ramp_u32_overflow"}
    d = (dcoef*t)>>16
    den = C-d if minus else C+d
    if int(den.min())<=0:
        return z|{"status":"nonpositive_divisor"}
    assert int(den.max())<=MASK
    L=q*den
    H=np.minimum(L+den-1,MASK)
    bounds, veto=fit(L,H,t)
    if bounds is None:
        return z|{"status":"no_integer_numerator","certificate":veto}
    A,B=bounds
    n=A+B*t
    q0=n>>k
    rem=n-q0*C
    p=q0*d
    assert np.all(n//den==q) and int(n.min())>=0 and int(n.max())<=MASK
    ok = p+rem < 2*den if minus else (q0-1)*d<=C+rem
    first=next((int(i) for i in np.flatnonzero(~ok)),None)
    z|={"A":A,"B":B,"numerator_max":int(n.max()),
        "max_p":int(p.max()),"max_p_plus_rem":int((p+rem).max())}
    cq=q0+((rem+p)>=den) if minus else q0-(rem<p)
    # For '+' validate actual exactness, not an unnecessarily conservative
    # sufficient proof at the lower interval endpoint.
    bad=np.flatnonzero(cq!=q)
    if len(bad):
        i=int(bad[0])
        return z|{"status":"one_correction_wrong","example":[i,int(q[i]),int(cq[i])],
                  "first_sufficient_condition_failure":first}
    if int(p.max())>MASK or (minus and int((p+rem).max())>MASK):
        return z|{"status":"carry_product_u32_overflow"}
    return z|{"status":"exact_and_one_correction","first_sufficient_condition_failure":first}


def fixtures(width):
    # Full tiles at fixed natural mantissa divisions, not chosen on #50 or any seed.
    phase = (1,5,9,13) if width==FINE else (9,)
    for lane in range(5):
        for e in range(-5,3):
            b=(e+127)<<23
            for p in phase:
                yield lane,b+(p<<19)


def fit_selftest():
    # A reproducible tiny independent exhaustive test of the certificate logic.
    import random
    rnd=random.Random(6073)
    for _ in range(800):
        W=rnd.randrange(2,9)
        L=np.array([rnd.randrange(25) for i in range(W)],dtype=np.int64)
        H=L+np.array([rnd.randrange(-2,20) for i in range(W)],dtype=np.int64)
        t=np.arange(W,dtype=np.int64)
        expected=any(np.all((L<=a+b*t)&(a+b*t<=H)) for a in range(25+20)
                     for b in range((25+20)//(W-1)+1))
        got,_veto=fit(L,H,t)
        assert bool(got)==expected
    return 800


def main():
    assert sha(REF.read_bytes())==PIN
    start=monotonic()
    tiny=fit_selftest()
    r={}
    with cyc.build() as (f,env):
        for W in (FINE,WIDE):
            h=sha256()
            table=[]
            for lane,w in fixtures(W):
                y=output_words(f,lane,w,W)
                h.update(struct.pack("<II",lane,w))
                h.update(y.tobytes())
                table.append(one(lane,w,y))
            c=Counter(a["status"] for a in table)
            r[W]={"complete_tiles":len(table),"exact_c_calls":len(table)*W,
                  "status_counts":dict(c),"outputs_sha256":h.hexdigest(),"rows":table}
            print(W,dict(c),flush=True)
    save("synth.json",{"scope":"fixed natural rows; one quantized ramp denominator, exact integer numerator synthesis",
         "synth_sha256":sha(Path(__file__).read_bytes()),"reference":env,"designs":r,
         "small_fixture_exhaustive_fit_tests":tiny,
         "elapsed_seconds":round(monotonic()-start,3)})


if __name__=="__main__":
    main()
