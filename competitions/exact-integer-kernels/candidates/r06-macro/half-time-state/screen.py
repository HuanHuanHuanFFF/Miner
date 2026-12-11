"""Two halfway charts: certify reachability before buying an output evaluator."""

from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
import json
from math import factorial
from pathlib import Path
import struct
from time import monotonic

HERE = Path(__file__).resolve().parent
WORK = 1 << 192
LO, HI, WIDTH = 0x3d000000, 0x41000000, 4096
SIGNS = (1, -1, 1, -1, -1)
NAMES = ("exp-", "exp+", "sigmoid-", "sigmoid+", "tanh")
FULL = (1 << len(NAMES)) - 1


def sha(data):
    return sha256(data).hexdigest()


def ceil_div(a, b):
    return -(-a // b)


def expo(a, b):
    assert a > 0 and b > 0
    k = a.bit_length()-b.bit_length()
    return k-((a < (b << k)) if k>=0 else ((a << -k) < b))


def arg(w):
    return F((w&0x7fffff)+(1<<23),1<<(150-(w>>23)))


def exp_minus(a):
    # a in [0,4]. Positive terms at a/16: exact rational sum and tail.
    # Fraction is used once for a tile start and once for its dyadic step.
    assert 0 <= a <= 4
    x = a/16
    t = s = F(1)
    for k in range(1,42):
        t *= x/k
        s += t
    h = s + t*x/42/(1-x/43)
    lo, hi = WORK/h**16, WORK/s**16
    return lo.numerator//lo.denominator, ceil_div(hi.numerator,hi.denominator)


def step_box(box, ratio):
    return box[0]*ratio[0]//WORK,ceil_div(box[1]*ratio[1],WORK)


def fword(a, b, tie=0):
    # tie = +/-1 models the limit from inside the chart on a cut;
    # tie = 0 does nearest-even. Only central normal outputs are evaluated.
    e = expo(a,b)
    assert -126 <= e < 23
    c,r = divmod(a << (23-e),b)
    incr = 2*r>b or (2*r==b and (tie>0 or (tie==0 and c&1)))
    return ((e+126)<<23)+c+incr


def out_pairs(a,b):
    return ((a,b),(b,a),(a,a+b),(b,a+b),(b-a,a+b))


def words(a,b,side=0):
    return tuple(fword(n,d,side*s) for (n,d),s in zip(out_pairs(a,b),SIGNS,strict=True))


def back(i, a, d):
    if i == 0:
        return a,d
    if i == 1:
        return d,a
    if i == 2:
        return a,d-a
    if i == 3:
        return d-a,a
    return d-a,d+a


def output_cell(i,w):
    e=(w>>23)-127
    m=(w&0x7fffff)+(1<<23)
    u=1<<(25-e)
    a,b = back(i,4*m-(1 if m==1<<23 else 2),u),back(i,4*m+2,u)
    if SIGNS[i]<0:
        a,b=b,a
    return a,b,(w&1)==0


def covers(a,b,cell):
    (l,ld),(h,hd),closed=cell
    left,right = a*ld-l*b,h*b-a*hd
    return left>=0 and right>=0 if closed else left>0 and right>0


def mask(q,cells):
    a,b=q
    return sum(covers(a,b,c)<<i for i,c in enumerate(cells))


def grid_box(e, chart, prec):
    a,b=e if not chart else (WORK-e[1],WORK-e[0])
    ea=expo(a,WORK)
    assert -7 <= ea <= -1 and expo(b,WORK)==ea
    s=prec-1-ea
    v=(a<<s)//WORK
    assert v==(b<<s)//WORK and 1<<(prec-1)<=v<1<<prec
    return v,s


def q_of(v,s,chart):
    if chart:
        v=(1<<s)-v
    return v*v,1<<(2*s)


def q_ordered(v,s,chart):
    q0,q1=q_of(v,s,chart),q_of(v+1,s,chart)
    return (q1,q0) if chart else (q0,q1)


def tie_free(e):
    a,b=e
    assert a>0 and b<WORK
    qa,qb=a*a,b*b
    u,v=words(qa,WORK*WORK),words(qb,WORK*WORK)
    assert u==v
    return (qa,qb),u


def ordinal(qref,chart, m,shift, y, flip_key, orders, examples, zword):
    lo,hi=q_ordered(m,shift,chart)
    left,right=words(*lo,1),words(*hi,-1)
    cuts=[]
    for i,(a,b) in enumerate(zip(left,right,strict=True)):
        assert abs(a-b)<=1
        if a!=b:
            ca,cb,_=output_cell(i,a)
            cut=cb # output_cell is oriented along increasing q, for all modes.
            n,d=cut
            assert lo[0]*d < n*lo[1] and n*hi[1]<hi[0]*d
            cuts.append((F(*cut),i))
    # Track a possible order inversion under an identical binade tuple.
    for a,i in cuts:
        for b,j in cuts:
            if i>=j or a==b:
                continue
            k=(*flip_key,i,j)
            w=int(a<b)
            prev=orders.setdefault(k,{})
            if w not in prev:
                prev[w]={"input":f"{zword:08x}","threshold_q":[str(a),str(b)]}
                if len(prev)==2 and not examples:
                    examples.update(key=list(k), projections=[NAMES[i],NAMES[j]],
                                    first_in_each_order=[prev[0],prev[1]])
    points=sorted({s for s,_ in cuts})
    order={}
    for j,q in enumerate(points,1):
        k=q.numerator*WORK*WORK
        al,ah=(a*q.denominator for a in qref)
        assert k<al or k>ah
        order[q]=(j,k<al)
    code=sum(v for _,v in order.values())
    assert 0<=code<=len(points)<=5
    ans=list(left)
    for q,i in cuts:
        if code>=order[q][0]:
            ans[i]=right[i]
    assert tuple(ans)==y
    e=25-shift
    P=(chart<<31)+((e+7)<<28)+((m-(1<<25))<<3)+code
    assert P<1<<32 and (P>>31)==chart and ((P>>28)&7)-7==e
    assert ((P>>3)&((1<<25)-1))+(1<<25)==m and (P&7)==code
    return len(points),P


def witness(w, y, cells, e, prec):
    L=max(F(*a) for a,_,_ in cells)
    H=min(F(*b) for _,b,_ in cells)
    assert 0<L<H<1
    out={}
    for c in (0,1):
        m,s=grid_box(e,c,prec)
        cand=(q_of(m,s,c),q_of(m+1,s,c))
        out["E" if not c else "C"]={
            "lower_chart_mantissa":m, "shift":s,
            "q_in_chart_order":[str(F(*q)) for q in cand],
            "output_words":[[f"{x:08x}" for x in words(*q)] for q in cand],
        }
    return {"zword":f"{w:08x}","p":prec,"outputs":[f"{a:08x}" for a in y],
            "joint_closed_q_box":[str(L),str(H)],"width_q":str(H-L),"charts":out}


def screening(w,e, ct, seen, orders, flip, digest):
    qref,y=tie_free(e)
    chart=int(e[0]>WORK//2)   # C when E is larger than 1/2.
    assert (e[1]<WORK//2 and chart==0) or (e[0]>WORK//2 and chart==1)
    cells=[output_cell(i,k) for i,k in enumerate(y)]
    raw_masks=[]
    for prec in (24,29):
        tmp=[]
        for c in (0,1):
            m,s=grid_box(e,c,prec)
            v=[mask(q_of(m+k,s,c),cells) for k in (0,1)]
            tmp.extend(v)
        joined=tmp[0]|tmp[1]|tmp[2]|tmp[3]
        all_ok=FULL in tmp
        ct[f"p{prec}:joint_gap_even_given_chart_choice"]+=not all_ok
        ct[f"p{prec}:joint_gap_adaptive_chart"]+=FULL not in tmp[2*chart:2*chart+2]
        for i,f in enumerate(NAMES):
            ct[f"p{prec}:no_point_even_given_chart_choice:{f}"]+=not (joined&(1<<i))
        if not all_ok and f"joint{prec}" not in seen:
            seen[f"joint{prec}"]=witness(w,y,cells,e,prec)
        if joined!=FULL and f"single{prec}" not in seen:
            d=witness(w,y,cells,e,prec)
            d["individual_missing"]=[f for i,f in enumerate(NAMES) if not (joined&(1<<i))]
            seen[f"single{prec}"]=d
        raw_masks+=tmp
    m,s=grid_box(e,chart,26)
    key=(chart,25-s,(w>>23)-127,*(k>>23 for k in y))
    n,P=ordinal(qref,chart,m,s,y,key,orders,flip,w)
    ct[f"p26:internal_distinct_cuts:{n}"]+=1
    ct["words"]+=1
    digest.update(struct.pack("<7I8B",w,*y,P,*raw_masks))


def main():
    t=monotonic()
    totals,seen,orders,flip, tiles = Counter(),{},{},{},[]
    stream=sha256()
    for be in range(8):
        unit=F(1,1<<(29-be))
        rat=exp_minus(unit)
        for offset in (0x118000,0x694000):
            base=LO+(be<<23)+offset
            assert arg(base+1)-arg(base)==2*unit
            e=exp_minus(arg(base)/2)
            ct=Counter()
            for w in range(base,base+WIDTH):
                screening(w,e,ct,seen,orders,flip,stream)
                e=step_box(e,rat)
            end=exp_minus(arg(base+WIDTH)/2)
            assert e[0]<=end[1] and end[0]<=e[1]
            totals.update(ct)
            tiles.append({"base":f"{base:08x}","count":WIDTH,"counts":dict(ct)})
    # Check the chart split at the actual natural input edge around 2*ln 2.
    t0=0x3fb17218
    a=exp_minus(arg(t0-1)/2)
    b=exp_minus(arg(t0)/2)
    assert a[0]>WORK//2 and b[1]<WORK//2
    for w in (LO,LO+1,t0-1,t0,t0+1,HI-2,HI-1):
        cs=Counter()
        screening(w,exp_minus(arg(w)/2),cs,seen,orders,flip,sha256())
    assert totals["words"]==16*WIDTH and "single29" not in seen
    # Data from a capacity test, not a chosen implementation precision.
    assert all(totals[f"p29:no_point_even_given_chart_choice:{f}"]==0 for f in NAMES)
    out={"words":totals["words"],"state_exp_interval_bits":192,
         "counts":dict(totals),"tiles":tiles,"fixed_chart_E_from":f"{t0:08x}",
         "separate_boundary_words":7,"finite_witnesses":seen,
         "first_opposite_cut_order":flip,"stream_sha256":stream.hexdigest(),
         "stream_schema":"u32le z, five RNE outputs, p26 ordinal packet, u8 E-lo/E-hi/C-lo/C-hi masks p24 then p29 (digest only)",
         "layout_sha256":sha((HERE/"LAYOUT.md").read_bytes()),
         "script_sha256":sha(Path(__file__).read_bytes()),
         "scope":"Complete fixed natural tiles. Exact bracket projection and cut ordinal model; not C, target retirement, or full domain.",
         "wall_seconds":round(monotonic()-t,3)}
    (HERE/"screen.json").write_bytes((json.dumps(out,indent=2)+"\n").encode("ascii"))
    print(out["counts"])
    print({k:v["zword"] for k,v in seen.items()},out["first_opposite_cut_order"])


if __name__=="__main__":
    main()
