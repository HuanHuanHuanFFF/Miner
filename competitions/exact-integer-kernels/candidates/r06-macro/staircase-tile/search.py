"""Complete fixed-word tiles; phase-box feasibility, then a carry-integral rival."""
from bisect import bisect_left
from contextlib import ExitStack
import ctypes as ct
from fractions import Fraction as F
import gzip
import json
import math
import numpy as np
from pathlib import Path
import platform
import struct
from tempfile import TemporaryDirectory
from time import perf_counter

from common import HERE, rp, t, hull, LANES, SHA, U, I, UP, IP, hx, oriented

NODES=256
CASELIST=[("old_quadratic_cut",4,0x40661000,4096),
          ("old_cubic_cut",1,0x40828000,32768)]
CASELIST.extend((f"regular_{j}_{e}",j,((e+127)<<23)|0x150000,8192)
                for e in (-1,0,1) for j in range(5))
MAX=(1<<32)-1


def ranges(r,Q,pl,ph,i):
    assert i>0
    return (Q*r[i]-ph+i-1)//i,(Q*(r[i]+1)-1-pl)//i+1


def verify_box_cut(r,Q,pl,ph,kind,w):
    if kind==0:
        a,b=ranges(r,Q,pl,ph,w[0]);assert a>=b
    else:
        i,j,l,h=w
        lo=F(ranges(r,Q,pl,ph,j)[0]-ranges(r,Q,pl,ph,i)[1],j-i)
        hi=F(ranges(r,Q,pl,ph,h)[1]-ranges(r,Q,pl,ph,l)[0],h-l)
        assert lo>=hi


def integerize(r, xs, Q, left, right, lo, hi):
    # S is the finest single plain signed product scale certified from the
    # midpoint slope; ONE encoding attempt per exact feasible phase box.
    rr=r[1:]; xx=xs[1:]
    a=(left+right)/2
    h=math.ceil(abs(a)*(len(xs)-1)+3)
    s=min(30,31-h.bit_length())
    if s<0:return None
    S=1<<s
    C=round(S*a)
    if not left<F(C,S)<right:return None
    L=(Q*rr-hi+xx-1)//xx
    H=(Q*(rr+1)-1-lo)//xx+1
    Blo=int(np.max(S*L-C*xx))
    Bhi=int(np.min(S*H-1-C*xx))
    if Blo>Bhi:return None
    B=(Blo+Bhi)//2
    A,D=divmod(B,S)
    vmax=max(C*(len(xs)-1)+D,D)
    vmin=min(C*(len(xs)-1)+D,D)
    if not (-(1<<31)<=vmin<=vmax<1<<31 and 0<=A<=MAX):return None
    K=A+(C*xs+D)//S
    if np.min(K)<0: return None
    pmin=max(lo,int(np.max(Q*r-xs*K)))
    pmax=min(hi,int(np.min(Q*(r+1)-1-xs*K)))
    if pmin>pmax:return None
    pp=(pmin+pmax)//2
    result=pp+xs*K
    assert int(np.min(result))>=0 and int(np.max(result))<=MAX
    assert (result//Q==r).all()
    return {"A":A,"C":C,"D":D,"s":s,"p":pp,"phase_window_exact":[pmin,pmax],
            "inner_min_max":[vmin,vmax],"outer_max":int(np.max(result))}


def nested(r, lib, k):
    n=len(r)
    Q=1<<k
    other=(U*n)(*r)
    ref=np.asarray(r,dtype=np.int64)
    xs=np.arange(n,dtype=np.int64)
    out=(I*8)()
    work=[(0,Q-1)]
    cuts=[]; feasible_but_unmaterialized=0
    count=0
    best_representative=None
    while work and count<NODES:
        lo,hi=work.pop()
        count+=1
        z=lib.staircase_box(n,other,Q,lo,hi,out)
        assert z>=0
        if z<2:
            a=list(out)[:1 if z==0 else 4]
            verify_box_cut(r,Q,lo,hi,z,a)
            cuts.append([lo,hi,z,a])
        else:
            left,right=F(out[0],out[1]),F(out[2],out[3])
            assert left<right
            sol=integerize(ref,xs,Q,left,right,lo,hi)
            if sol:
                return {"status":"integer_exact","visited":count,"cuts":len(cuts),"coef":sol,
                        "veto":cuts}
            if lo==hi:
                feasible_but_unmaterialized+=1
                best_representative=[lo,str(left),str(right)]
            else:
                mid=(lo+hi)//2
                work.extend(((mid+1,hi),(lo,mid)))
    eliminated=sum(hi-lo+1 for lo,hi,_,_ in cuts)
    rem=sum(hi-lo+1 for lo,hi in work)
    assert eliminated+rem+feasible_but_unmaterialized==Q
    return {"status":"excluded_even_real_inner" if eliminated==Q else "not_resolved",
            "visited":count,"cuts":len(cuts),"phase_points_proven_impossible":eliminated,
            "phase_points_unexamined":rem,"real_singletons_not_materialized":feasible_but_unmaterialized,
            "unmaterialized_example":best_representative,"veto":cuts}


def carried(t,s,b):
    r=t+b
    q=r>>s
    return q*(r-((q+1)<<(s-1)))


def triangle(i,j,k, g):
    return (j-i)*(g[k]-g[i])-(k-i)*(g[j]-g[i])


def area_cut(x,y,gi,ws):
    assert sum(ws)==sum(a*b for a,b in zip(ws,x))==sum(a*b for a,b in zip(ws,gi))==0
    v=abs(sum(w*p for w,p in zip(ws,y)))
    return 2*v>sum(map(abs,ws))


def cplane(ref,g,limit=46):
    """Unrestricted real coefficients on the EXACT stepped feature G(t).

    This changes the representation, not the continuous quadratic radius.
    Only use alternating exchange while all oriented minors are positive.
    """
    n=len(ref)
    a=[i*(n-1)//3 for i in range(4)]
    last=F(-1)
    for its in range(1,limit+1):
        mat=[triangle(*[t for j,t in enumerate(a) if j!=i],g) for i in range(4)]
        if min(mat)<=0:return {"status":"rank_drop","visited":its}
        w=[v*(-1)**i for i,v in enumerate(mat)]
        y=[ref[i] for i in a]
        num=sum(u*v for u,v in zip(w,y));den=sum(mat)
        err=F(abs(num),den)
        assert err>last
        last=err
        if err>F(1,2):
            G=[g[i] for i in a]
            assert area_cut(a,y,G,w)
            return {"status":"impossible_free_C","radius":str(err),"witness":[a,y,G,w],"visited":its}
        s=[(1 if v>0 else -1)*(1 if num>=0 else -1) for v in w]
        c0,c1,c2=[F(v)-err*q for v,q in zip(y[:3],s[:3])]
        t0,t1,t2,_=a
        cc=((t1-t0)*(c2-c0)-(t2-t0)*(c1-c0))/triangle(t0,t1,t2,g)
        bb=(c1-c0-cc*(g[t1]-g[t0]))/(t1-t0)
        aa=c0-bb*t0-cc*g[t0]
        scale=math.lcm(aa.denominator,bb.denominator,cc.denominator)
        A,B,C=(int(scale*x) for x in (aa,bb,cc))
        z,at,pol=max(((abs(y*scale-A-B*i-C*u),i,y*scale-A-B*i-C*u)
                     for i,(y,u) in enumerate(zip(ref,g))),key=lambda v:v[0])
        if F(z,scale)<=err:
            return {"status":"feature_exact","radius":str(err),"affine_coeff":[str(v) for v in (aa,bb,cc)],"visited":its}
        k=bisect_left(a,at)
        si=1 if pol>0 else -1
        if k==0:
            a=([at]+a[1:]) if si==s[0] else ([at]+a[:-1])
        elif k==4:
            a=(a[:-1]+[at]) if si==s[-1] else (a[1:]+[at])
        elif si==s[k-1]:
            a[k-1]=at
        else:
            assert si==s[k]
            a[k]=at
    return {"status":"unknown", "visited":limit}


def integrated(r,lib,k):
    n=len(r)
    s=max(5,(n.bit_length()-1)-6)  # fixed 64-step-cell geometry
    b=1<<(s-1)
    cols=[carried(i,s,b) for i in range(n)]
    assert cols[0]==0
    data=cplane(r,cols)
    data.update({"s":s,"b":b})
    # A realizable two-product layout has just a signed power-of-two
    # amplitude *after* the integral. The free-C test already includes it.
    if data["status"]!="feature_exact":
        return data
    a,beta,amp=(F(x) for x in data["affine_coeff"])
    vv=abs(amp)*(1<<k)
    cb=0
    if vv>=F(1,2):
        d=max(0,vv.numerator.bit_length()-vv.denominator.bit_length())
        if vv < 1<<d:d=max(0,d-1)
        z0=1<<d
        cb= z0 if abs(vv-z0)<=abs(vv-2*z0) else 2*z0
        if amp<0:cb=-cb
    q=1<<k
    L=[q*v-cb*g for v,g in zip(r,cols)];H=[v+q for v in L]
    assert max(map(abs,L))<1<<35
    buf=(I*8)()
    test=lib.given_box(n,(I*n)(*L),(I*n)(*H),buf)
    assert test>=0
    if test<2:
        a=list(buf)[:1 if test==0 else 4]
        if test==0: assert L[a[0]]>=H[a[0]]
        else:
            i,j,x,y=a
            assert F(L[j]-H[i],j-i)>=F(H[y]-L[x],y-x)
        data.update({"materialization":"dyadic_amplitude_excluded","fixed_amplitude":cb,"cut":a})
        return data
    lo,hi=F(buf[0],buf[1]),F(buf[2],buf[3])
    a0,a1=math.floor(lo)+1,math.ceil(hi)-1
    if a0>a1:
        data.update({"materialization":"no_integer_slope","fixed_amplitude":cb,"slope_interval":[str(lo),str(hi)]})
        return data
    A=(a0+a1)//2
    Lp=max(v-i*A for i,v in enumerate(L)); Hp=min(v-i*A-1 for i,v in enumerate(H))
    assert Lp<=Hp
    p=(Lp+Hp)//2
    num=[p+A*i+cb*v for i,v in enumerate(cols)]
    assert 0<=min(num)<=max(num)<=MAX and all(v//q==z for v,z in zip(num,r))
    data.update({"materialization":"integer_exact","coef":{"A":A,"amp":cb,"s":s,"b":b,"p":p,
                                                            "outer_max":max(num)}})
    return data


def main():
    start=t.stamp()
    saved=[]; cut_rows=[]
    with TemporaryDirectory(prefix=".st-search-",dir=HERE) as tmp, ExitStack() as stack:
        work=Path(tmp)
        lib=rp.oracle(work); stack.callback(t.release,lib)
        box=hull(work);stack.callback(t.release,box)
        for j,(name,lane,base,n) in enumerate(CASELIST):
            t0=perf_counter()
            outputs=rp.dense(lib,lane,base,n)
            vals=oriented(outputs,lane)
            # Single physical choice: use the *largest* final quotient that
            # can hold every observed word plus its full rounding cell.
            k=32-vals[-1].bit_length()
            while (vals[-1]+1)*(1<<k)>1<<32:k-=1
            assert 1<=k<32 and (vals[-1]+1)*(1<<k)<=1<<32
            ans=nested(vals,box,k)
            cuts=ans.pop("veto")
            cut_rows.extend([j,*p] for p in cuts)
            alt=integrated(vals,box,k)
            saved.append({"index":j,"id":name,"lane":LANES[lane],"lane_number":lane,
                          "raw_magnitude_base":hx(base),"n":n,"outer_k":k,"span":vals[-1],
                          "word0":hx(outputs[0]),
                          "exact_c_little_endian_words_sha256":SHA(struct.pack(f"<{n}I",*outputs)),
                          "nested":ans,"integrated":alt,"seconds":perf_counter()-t0})
            print(name,LANES[lane],k,ans["status"],ans["visited"],alt["status"],alt.get("materialization"),flush=True)
    raw=b"".join(json.dumps(x,separators=(",",":")).encode()+b"\n" for x in cut_rows)
    data=gzip.compress(raw,mtime=0)
    (HERE/"phase-veto.jsonl.gz").write_bytes(data)
    receipt={"start":start,"end":t.stamp(),"seed":None,"node_budget_per_tile":NODES,
             "fixed_geometry":"max outer k; alternate 64 integrated staircase bins, b=S/2; no coefficient sweeps",
             "intp":{"host":platform.platform(),"numpy":np.__version__},
             "sources":{x:SHA((HERE/x).read_bytes()) for x in ("hull.c","common.py","search.py")},
             "exact_template_sha256":t.HASH["template.c"],"header_sha256":t.HASH["eik.h"],
             "rows":saved,
             "veto":{"rows":len(cut_rows),"raw_sha256":SHA(raw),"gzip_sha256":SHA(data)}}
    (HERE/"search.json").write_bytes((json.dumps(receipt,indent=2)+"\n").encode("ascii"))


if __name__=="__main__":
    main()
