"""Shared translated intercept. All enclosure calculations rational."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
import json
from math import ceil, factorial
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
PRE = HERE.parent/"activation-words"
PINS = {"check.py":"ca10f3f67e1719b5b83bc409f5c6e92c7da9c2a8a616695edd709be14bc0f45c",
        "synth.py":"a5a96472a79416c44e4084ef826b995e8861e91bc68bf592d1a28008da140381",
        "price.py":"a5dfefafc1abc4ef53bd7e94eafd7ffda8d831d140827603cb81f6af97fbec47",
        "machine.py":"3b9b9c56ec2aab14d2fd2221e35e808b26b04f916a8df41754816229418f546f"}


def digest(b):
    return sha256(b).hexdigest()


def sha(p):
    return digest((HERE/p).read_bytes())


def save(n,obj):
    (HERE/n).write_bytes((json.dumps(obj,indent=2)+"\n").encode())


assert all(sha(PRE/n)==d for n,d in PINS.items())
sys.path.insert(0,str(PRE))
from synth import M, S, BASE, FN, fy, power, unique
from check import ARCH, PROBE
T,Q = 32768,16384


def coeffs(g):
    a = ([0,1,-1],[0,-1,1],[1,0,-1])[g]
    p = [0,1]
    for _ in range(5):
        yield p
        b = [0]*(len(p)+len(a)-2)
        for i,v in enumerate(p[1:],1):
            for j,u in enumerate(a):
                b[i+j-1] += i*v*u
        p = b


def ext(poly,ends):
    return [sum(v*ends[i if v>0 else 1-i]**d for d,v in enumerate(poly)) for i in (0,1)]


def interval(g,i):
    w = BASE+2*T*i+S*(g==1)
    lo,hi = fy(g,w),fy(g,w+2*T-1)
    return w,[min(lo+hi),max(lo+hi)]


def row(g,i):
    w,ends = interval(g,i)
    idx = 256+i if g==2 else ((w^(w<<8))>>24)&255
    ex = list(map(power,ends))
    proof = {"chart":g,"base":f"{w:08x}","index":idx,"exponents":ex}
    fail = (0,0,0)
    if ex[0]!=ex[1]:
        return fail,proof|{"kind":"seam"}
    b = ex[0]
    center = fy(g,w+T)
    # Taylor in z=t/T. 1/256 = T/M.
    jets = []
    for j,poly in enumerate(coeffs(g)):
        r = F(M*Q*(1<<(-b)),256**j*factorial(j))
        jets.append([r*x for x in ext(poly,center if j<4 else ends)])
    # z^3 ~ 3z/4, remainder <= 1/4.
    slope = [(v+3*c/4)/T for v,c in zip(jets[1],jets[3])]
    a = unique(round(v) for v in slope)
    c = unique(round(v/64) for v in jets[2])
    dc = [v-64*c for v in jets[2]]
    # Center the two floor operations. H moves U by one Q14 tick of rank.
    goal = [M*Q*(126+b)+v+d/2+9216+F(1,2) for v,d in zip(jets[0],dc)]
    ideal = [T+(v-a)*(1<<24) for v in slope]
    H = unique(round((v-u)/Q) for v,u in zip(goal,reversed(ideal)))
    U = unique(round(v)-H*Q for v in goal)
    linear = a+F(U-T,1<<24)
    errors = [max(abs(v-Q*H-U) for v in goal),
              max(abs(v-linear) for v in slope)*T,
              max(map(abs,dc))/2,max(map(abs,jets[3]))/4,
              max(map(abs,jets[4])),F(64),F(1,2)]
    ub = abs(U)+abs(a)*T
    vb = abs(U)+abs(c)*T
    prod = ((vb+65535)//65536)*T
    limits = [ub,vb,prod,ub+(prod+255)//256]
    proof.update(A=a,C=c,U=U,H=H,absolute=limits,err_micro=[ceil(r*10**6) for r in errors],
                 sum_micro=ceil(sum(errors)*10**6))
    if not (-T<=a<T and -T<=c<T and 0<H<S and max(limits)<S):
        return fail,proof|{"kind":"width"}
    if sum(errors)>=1024:
        return fail,proof|{"kind":"error"}
    return (H,U,(c<<16)+(a%65536)),proof|{"kind":"active"}


def build():
    table,rows,stats = [None]*384,[],[]
    for g in range(3):
        for i in range(128):
            cell,r = row(g,i)
            assert table[r["index"]] is None
            table[r["index"]] = cell
            rows.append(r)
        live = [r for r in rows[-128:] if r["kind"]=="active"]
        stats.append({"counts":dict(Counter(v["kind"] for v in rows[-128:])),
                      "max_error_micro":max(r["sum_micro"] for r in live),
                      "max_abs":list(map(max,zip(*(r["absolute"] for r in live)))),
                      "ranges":{k:[min(r[k] for r in live),max(r[k] for r in live)] for k in ("A","C","U")}})
    raw = b"".join(struct.pack("<Iii",*v) for v in table)
    inc = ("static const struct entry bank[384] = {\n"+
           "".join("  {%du,%d,%d},\n"%v for v in table)+"};\n").encode("ascii")
    return raw,inc,{"script":sha("design.py"),"plan":sha("PLAN.md"),"parents":PINS,"rows":rows,
                    "table":digest(raw),"source":digest(inc),"bytes":len(raw),"stats":stats}


if __name__=="__main__":
    bank,source,d = build()
    (HERE/"bank.bin").write_bytes(bank)
    (HERE/"bank.inc").write_bytes(source)
    save("design.json",d)
    print(d["stats"])
