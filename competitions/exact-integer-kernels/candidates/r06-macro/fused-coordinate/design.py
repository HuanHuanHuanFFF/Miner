"""No fitting samples. Interval exponentials, scaled jets and two address maps."""
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from math import factorial
from pathlib import Path
import json
import struct

HERE = Path(__file__).resolve().parent
Q,S,N = 1<<32,1<<31,1<<23
EXP_BASE = 0x3f000000
LO = 0x3d000000
CAP = 16


def dig(raw):
    return sha256(raw).hexdigest()


def sha(n):
    return dig((HERE/n).read_bytes())


def save(n,x):
    (HERE/n).write_bytes((json.dumps(x,indent=2)+"\n").encode("ascii"))


@lru_cache(maxsize=512)
def box(x):
    assert abs(x) <= 8
    if x < 0:
        a,b = box(-x)
        return 1/b,1/a
    t = a = F(1)
    for n in range(1,41):
        t *= x/(16*n)
        a += t
    b = a+2*t*x/(16*41)
    u = 1<<168
    l,h = int(a*u),int(b*u)+1
    for _ in range(4):
        l,h = l*l//u,(h*h+u-1)//u
    return F(l,u),F(h,u)


def log2_box():
    a = sum(F(2,(2*j+1)*3**(2*j+1)) for j in range(64))
    return a,a+F(3,129*3**129)


def same(x):
    a,b = x
    assert a == b
    return a


def headers():
    logs = log2_box()
    edges = []
    rs = []
    common = []
    for sign in (0,1):
        for i in range(128):
            e = (i>>4)-5
            start = (LO+(i<<19)) | (sign<<31)
            c = F(33+2*(i%16),32)*F(2)**e*(-1)**sign
            k = same(round(c/z) for z in logs)
            A = 3*(1<<(7+e))*(-1)**sign
            B = same(round(S+3*S*(c-k*z)/2-A*(start+(1<<18))) for z in logs)
            H = EXP_BASE+(k<<23)
            assert -32768 <= A < 32768 and 0 < H < S
            rs.append((H|(A&65535), B%Q))
            for t in (0,(1<<19)-1):
                w = start+t
                P = A*w+B
                real = F(N+(w%N))*F(2)**(e-23)*(-1)**sign
                for z in logs:
                    ideal = S+3*S*(real-k*z)/2
                    assert abs(P-ideal) <= F(1,2) and 0 < ideal < Q and 0<P<Q
                edges.append(P)
    for i in range(8):
        A = 2 << i
        B = -A*((121+i)<<23)
        for sign in (0,S):
            for t in (0,N-1):
                w = sign+((122+i)<<23)+t
                assert (w*A+B)%Q == (N+t)*A
        common.append((A,B%Q))
    return rs,common,[min(edges),max(edges)]


def interval(kind,t):
    a,b = box(t)
    if kind == "exp":
        return a,b
    if kind == "T":
        return (a-1)/(a+1),(b-1)/(b+1)
    return 1/(1+b),1/(1+a)


def power(f):
    k = f.numerator.bit_length()-f.denominator.bit_length()
    return k-int(f<F(2)**k)


def derivs(kind):
    f = {"exp":[0,1],"T":[F(1,2),0,F(-1,2)],"D":[0,-1,1]}[kind]
    p = [0,1]
    for _ in range(6):
        yield p
        q = [0]*(len(p)+len(f)-2)
        for i,x in enumerate(p[1:],1):
            for j,y in enumerate(f):
                q[i+j-1] += i*x*y
        p = q


def ext(p,ab):
    return [sum(c*ab[k if c>=0 else 1-k]**j for j,c in enumerate(p)) for k in (0,1)]


def row(exp,j):
    if not exp and j in (0,35):
        return (0,0,0,0),0,None
    a,b = (F(j-32,48),F(j-31,48)) if exp else (F(j,32),F(j+1,32))
    kind = "exp" if exp else "T" if j<35 else "D"
    left,right = interval(kind,a),interval(kind,b)
    scope = (min(left[0],right[0]),max(left[1],right[1]))
    if exp:
        E = -1 if j<32 else 0
        bias = -S if j<32 else 0
    else:
        E = same(power(z) for z in (right if kind=="T" else left))
        bias = 0
        assert scope[1] < (F(1,2) if kind=="T" else F(1,4))
    scale = 1<<(31-E)
    floor_min = 0 if exp else 1<<30
    assert scope[0]*scale+bias > floor_min+CAP and scope[1]*scale+bias < Q-CAP
    p = list(derivs(kind))
    y = interval(kind,(a+b)/2)
    coef = [[v*scale*(b-a)**i/factorial(i) for v in ext(d,y)] for i,d in enumerate(p[:5])]
    c0 = same(round(coef[0][k]-coef[4][1-k]/128)+bias for k in (0,1))
    c1 = same(round(x) for x in coef[1])
    c2 = same(round(coef[2][k]+coef[4][k]/4) for k in (0,1))
    c3 = same(round(x) for x in coef[3])
    bound2 = abs(c2)+(abs(c3)+1)//2
    bound1 = abs(c1)+(bound2+1)//2
    assert bound1 < S and bound2 < S and abs(c3)<S
    cheb = max(map(abs,coef[4]))/128
    rem = max(map(abs,ext(p[5],scope)))*scale*((b-a)/2)**5/120
    coord = F(2,3) if exp else F(0)
    err = cheb+rem+F(15,16)+F(7,4)+coord
    assert err < CAP,(j,kind,float(err))
    return (c0,c1,c2,c3),-E,[err,cheb,rem,bound1,bound2]


def make():
    hs,common,edges = headers()
    exp = [row(True,i) for i in range(64)]
    act = [row(False,i) for i in range(256)]
    tables = {"he":hs, "ha":common, "je":[r[0] for r in exp],
              "ja":[r[0] for r in act],"m":[(r[1],) for r in act]}
    results = {}
    for name,rs in (("exp",exp),("activation",act)):
        upper = [max(x) for x in zip(*(r[2] for r in rs if r[2]))]
        results[name] = {"tick_error_ceil_micro":[-((-v*10**6)//1) for v in upper[:3]],
                         "max_abs_inner":upper[3:]}
    return tables,{"bounds":results,"exp_P_extremes":edges}


def encode(tables):
    raw = bytearray()
    src = ""
    for k,rs in tables.items():
        fmt,kind = ("B","uint8_t") if k=="m" else ("II","struct header") if k[0]=="h" else ("Iiii","struct coeff")
        src += f"static const {kind} {k}[{len(rs)}] = {{\n"
        for r in rs:
            raw += struct.pack("<"+fmt,*r)
            src += ("  "+str(r[0])+",\n" if k=="m" else "  {"+",".join(map(str,r))+"},\n")
        src += "};\n"
    return bytes(raw),src.encode("ascii")


if __name__=="__main__":
    tab,out = make()
    binary,src = encode(tab)
    (HERE/"bank.inc").write_bytes(src)
    (HERE/"bank.bin").write_bytes(binary)
    out.update({"generator":sha("design.py"),"plan":sha("PLAN.md"),
                "data_bytes":len(binary),"bank_hash":dig(binary),"inc_hash":dig(src)})
    save("design.json",out)
    print(out)
