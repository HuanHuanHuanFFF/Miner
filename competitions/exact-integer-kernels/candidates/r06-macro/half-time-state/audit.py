"""Independent finite witnesses, small disjoint certificates, and pinned exact-c."""

import ctypes as ct
from decimal import Decimal, localcontext
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
import json
import os
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic

from screen import HERE, WORK, arg, exp_minus, step_box, tie_free

ROOT=HERE.parents[4]
KIT=ROOT/".runtime/eik-r01"
PIN={"template.c":"3c18cfc155333a15fb5e3b8fffa041b793e5892f13f8b4b1c67d5424da0ca2df",
     "eik.h":"a87eb20f00a6261f17fdd575cb72bf5f19c78eca6515ac35e2c900a2269c56ca"}
SIGN=1<<31


def sha(b):
    return sha256(b).hexdigest()


def pw(e):
    return F(2)**e


def fp(w):
    return ((w&0x7fffff)+0x800000)*pw((w>>23)-150)


def power(x):
    b=x.numerator.bit_length()-x.denominator.bit_length()
    return b-int(x<pw(b))


def round_word(x, tie_direction=0):
    b=power(x)
    y=x*pw(23-b)
    k=round(y)
    if tie_direction and y.denominator==2:
        k=y//1+int(tie_direction>0)
    return ((126+b)<<23)+k


def arr(q):
    return (q,1/q,q/(1+q),1/(1+q),1-2*q/(1+q))


def in_left(q):
    return tuple(round_word(y,s) for y,s in zip(arr(q),(1,-1,1,-1,-1),strict=True))


def in_right(q):
    return tuple(round_word(y,s) for y,s in zip(arr(q),(-1,1,-1,1,1),strict=True))


def inv(k,y):
    return (lambda:y,lambda:1/y,lambda:y/(1-y),lambda:1/y-1,lambda:2/(1+y)-1)[k]()


@lru_cache(None)
def true_box(w):
    x=fp(w)/2
    with localcontext(prec=87):
        d=Decimal(x.numerator)/Decimal(x.denominator)
        assert F(d)==x
        z=(-d).exp()
        a,b=F(z.next_minus()),F(z.next_plus())
    y=tuple(map(round_word,arr(a*a)))
    assert y==tuple(map(round_word,arr(b*b)))
    return a,b,y


def bracket(a,b,c,p):
    lo,hi=(a,b) if c==0 else (1-b,1-a)
    e=power(lo)
    assert e==power(hi)
    u=pw(e-p+1)
    i=lo//u
    assert i==hi//u
    l,h=i*u,(i+1)*u
    q0,q1=(l*l,h*h) if c==0 else ((1-l)**2,(1-h)**2)
    assert q0!=q1
    return q0,q1,i,p-1-e,(lo/(u/8)//1)&7


@lru_cache(None)
def flags(w):
    a,b,y=true_box(w)
    assert a>F(1,2) or b<F(1,2)
    chart=int(a>F(1,2))
    q0,q1,m,s,j=bracket(a,b,chart,26)
    low,high=sorted((q0,q1))
    yl,yr=in_left(low),in_right(high)
    cuts={}; active=0
    for k in range(5):
        if yl[k]!=yr[k]:
            assert abs(yl[k]-yr[k])==1
            v=inv(k,(fp(yl[k])+fp(yr[k]))/2)
            assert low<v<high
            cuts[k]=v
            active |= 1<<k
    borders=[low,*sorted(set(cuts.values())),high]
    partial=set()
    for l,h in zip(borders[:-1],borders[1:],strict=True):
        p=tuple(map(round_word,arr((l+h)/2)))
        assert all(v in (x,z) for v,x,z in zip(p,yl,yr,strict=True))
        partial.add(sum(1<<k for k in cuts if p[k]==yr[k]))
    assert all(v in (x,z) for v,x,z in zip(y,yl,yr,strict=True))
    tag=sum(1<<k for k in cuts if y[k]==yr[k])
    # Even granting the other chart (may be much coarser), these particular
    # words can require the smaller chart for any endpoint-only decoder.
    l,r=sorted(bracket(a,b,1-chart,26)[:2])
    alt_left,alt_right=in_left(l),in_right(r)
    missing=[k for k,v in enumerate(y) if v not in (alt_left[k],alt_right[k])]
    return {"chart":chart,"p26_exp":25-s,"p26_lower_mantissa":m,"subcell":j,"active":active,
            "tag":tag,"across_entire_cell":partial,"left":yl,"right":yr,"y":y,
            "cuts":cuts,"alternative_chart_missing":missing}


def candidates(active,tag):
    # Enumerate the 32 possible fixed projection direction labels.
    return frozenset(x for x in range(32) if all(
        x>>k&1 == tag>>k&1 for k in range(5) if active>>k&1))


def disjoint(rows):
    # A codebook needs one distinct label per pairwise-disjoint requirement.
    # Remove supersets before the independent clique search.
    sets={candidates(a,l):(a,l,w) for a,l,w in rows}
    if not sets:
        return []
    it=sorted(sets,key=lambda u:(len(u),tuple(sorted(u))))
    cf=[]
    for q in it:
        if not any(p<=q for p in cf):
            cf.append(q)
    best=[]
    def visit(todo,used):
        if len(todo)+len(used)<=len(best):
            return
        if not todo:
            best[:]=used
            return
        x,*tail=todo
        visit([v for v in tail if v.isdisjoint(x)],[*used,x])
        visit(tail,used)
    visit(cf,[])
    assert all(x.isdisjoint(y) for i,x in enumerate(best) for y in best[:i])
    return [{"active":a,"required":m,"zword":w,"compatible_labels":sorted(r)}
            for r in best for a,m,w in [sets[r]]]


def proof_checks(s,b):
    reps={}
    for k,d in s["finite_witnesses"].items():
        w=int(d["zword"],16)
        l,h,y=true_box(w)
        assert tuple(int(v,16) for v in d["outputs"])==y
        ends=[]
        for i,v in enumerate(y):
            a,c=(fp(v-1)+fp(v))/2,(fp(v+1)+fp(v))/2
            ends.append(sorted((inv(i,a),inv(i,c))))
        L,H=max(v[0] for v in ends),min(v[1] for v in ends)
        assert [str(L),str(H)]==d["joint_closed_q_box"]
        assert L<l*l<=h*h<H
        ps=[]
        for c in (0,1):
            B=d["charts"]["C" if c else "E"]
            q0,q1,m,sh,_=bracket(l,h,c,d["p"])
            assert [str(q0),str(q1)]==B["q_in_chart_order"]
            assert (m,sh)==(B["lower_chart_mantissa"],B["shift"])
            assert all(p<L or p>H for p in (q0,q1)) # closed-cell exclusion
            ps.extend((q0,q1))
        impossible=[i for i,(L,H) in enumerate(ends) if all(p<L or p>H for p in ps)]
        if "individual_missing" in d:
            assert impossible==[i for i,k in enumerate(("exp-","exp+","sigmoid-","sigmoid+","tanh"))
                                if k in d["individual_missing"]]
        reps[k]={"outside_even_closed_cells":True,"projections_missing_even_alone":impossible}
    natural=b["natural_partial_flag_witnesses"]
    whole=b["all_cut_cells_partial_flag_witnesses"]
    forced=[[],[]]
    for only_real,rr in ((True,natural),(False,whole)):
        for A,L,w in rr:
            z=flags(int(w,16))
            assert A==z["active"]
            assert L==z["tag"] if only_real else L in z["across_entire_cell"]
            if only_real and z["alternative_chart_missing"]:
                forced[z["chart"]].append((A,L,w))
    flip=s["first_opposite_cut_order"]
    z0,z1=[flags(int(q["input"],16)) for q in flip["first_in_each_order"]]
    a,j=flip["key"][-2:]
    assert (z0["chart"],z0["p26_exp"])==(z1["chart"],z1["p26_exp"])
    assert z0["cuts"][a]>z0["cuts"][j] and z1["cuts"][a]<z1["cuts"][j]
    for d,z in zip(flip["first_in_each_order"],(z0,z1),strict=True):
        assert [str(z["cuts"][i]) for i in (a,j)]==d["threshold_q"]
    frac=b["fraction_only_three_bit_subcell_veto"]
    for i,(r,vlo,vhi,v) in enumerate(frac["witness"]):
        w=int(r,16); z=flags(w); k=frac["key"][-1]
        assert [z["chart"],z["p26_exp"],z["subcell"],w>>23,z["y"][k]>>23,k]==frac["key"]
        assert [z["left"][k],z["right"][k],z["y"][k]]==[int(x,16) for x in (vlo,vhi,v)]
        assert z["tag"]>>k&1==i
    a,c=disjoint(natural),disjoint(whole)
    assert len(a)>8 and len(c)==14
    return {"joint_gap_closed_witnesses":reps,"natural_disjoint_sets":a,"entire_packet_disjoint_sets":c,
            "mandatory_chart_sets_even_with_alternate_endpoint_choice":[disjoint(x) for x in forced],
            "partial_flag_constraints_checked":[len(natural),len(whole)],
            "fixed_order_and_fixed_subcell_counterexamples_confirmed":True}


def exact(s):
    for f,v in PIN.items():
        assert sha((KIT/f).read_bytes())==v
    cc=os.environ.get("CC","gcc")
    fl=["-std=c11","-O2","-ffreestanding","-fno-builtin","-ftrivial-auto-var-init=zero",
        "-fsanitize=undefined","-fsanitize-undefined-trap-on-error","-include",str(KIT/"eik.h")]
    full=sha256()
    attempts=0
    with TemporaryDirectory(prefix="half-state-exact-",dir=ROOT/".runtime") as name:
        t=Path(name)
        dll=t/("ref.dll" if os.name=="nt" else "ref.so")
        env=os.environ|dict.fromkeys(("TMP","TEMP","TMPDIR"),str(t))
        subprocess.run([cc,*fl,"-shared",*(["-static-libgcc"] if os.name=="nt" else ["-fPIC"]),
                        str(KIT/"template.c"),"-o",str(dll)],cwd=t,env=env,timeout=50,check=True)
        lib=ct.CDLL(str(dll))
        try:
            funcs=[getattr(lib,"eik_"+n) for n in ("exp","sigmoid","tanh")]
            for f in funcs:
                f.argtypes=[ct.c_uint32]
                f.restype=ct.c_uint32
            X,S,T=funcs
            for r in s["tiles"]:
                base=int(r["base"],16)
                step=exp_minus((arg(base+1)-arg(base))/2)
                e=exp_minus(arg(base)/2)
                for w in range(base,base+r["count"]):
                    words=(X(w|SIGN),X(w),S(w|SIGN),S(w),T(w-0x800000))
                    assert words==tie_free(e)[1],(hex(w),words)
                    full.update(struct.pack("<5I",*words))
                    attempts+=len(words)
                    e=step_box(e,step)
        finally:
            import _ctypes
            (_ctypes.FreeLibrary if os.name=="nt" else _ctypes.dlclose)(lib._handle)
    assert attempts==5*s["words"]
    return {"projected_words":attempts,"input_words":s["words"],"scope":"reference only, no C candidate",
            "exact_c_and_header_sha256":PIN,"output_u32le_in_tile_order_sha256":full.hexdigest(),
            "compiler":subprocess.check_output([cc,"--version"],text=True).splitlines()[0],"flags":fl}


def main():
    t=monotonic()
    a,b=[(HERE/n).read_bytes() for n in ("screen.json","codebook.json")]
    s,c=map(json.loads,(a,b))
    assert c["screen_receipt_sha256"]==sha(a) and s["script_sha256"]==sha((HERE/"screen.py").read_bytes())
    assert c["driver_sha256"]==sha((HERE/"codebook.py").read_bytes())
    p=proof_checks(s,c)
    print("Independent disjoint certificates:",len(p["natural_disjoint_sets"]),
          len(p["entire_packet_disjoint_sets"]),
          "forced by the finite words:",[len(u) for u in p["mandatory_chart_sets_even_with_alternate_endpoint_choice"]],
          flush=True)
    r=exact(s)
    out={"screen_sha256":sha(a),"codebook_sha256":sha(b),"driver_sha256":sha(Path(__file__).read_bytes()),
         "finite_arithmetic":p,"exact_c":r,"status":"PASS","wall_seconds":round(monotonic()-t,3)}
    (HERE/"audit.json").write_bytes((json.dumps(out,indent=2)+"\n").encode("ascii"))
    print("PASS",r["projected_words"],"exact-c projected words, natural witness conditions preserved")


if __name__=="__main__":
    main()
