"""The input exponent moves from operand width to a single terminal shift."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from importlib import util
from pathlib import Path
import json
import struct

HERE=Path(__file__).resolve().parent
LO,M,T,Q,S=0xbd000000,1<<23,65536,65536,1<<31
ARCH=("rv32im","thumbv6m")


def digest(b):
    return sha256(b).hexdigest()


def sha(p):
    return digest((HERE/p).read_bytes())


def save(n,d):
    (HERE/n).write_bytes((json.dumps(d,indent=2)+"\n").encode())


def base():
    p=HERE.parent/"embedded-step/synth.py"
    assert sha(p)=="edbd0751e272ee184327936a102cbfe761a97c7b509cd3ddbcdf7188aac8ec39"
    spec=util.spec_from_file_location("exp_tools",p)
    h=util.module_from_spec(spec)
    spec.loader.exec_module(h)
    return h


def make():
    h=base()
    table=[]
    rows=[]
    for i in range(256):
        w=LO+i*2*T+T
        e=i//64-5
        step=F(2)**e/M
        center=(M+w%M)*step
        delta=T*step
        top=h.exp(center-delta)[1]
        assert F(1,2)<h.exp(center+delta)[0]<top<1
        y=[v*(1<<40) for v in h.exp(center)]
        P1=[-v*delta for v in y]
        P2=[v*delta**2/2 for v in y]
        P3=[-v*delta**3/6 for v in y]
        slope=[(a+3*b/4)/T for a,b in zip(P1,P3)]
        scale=1<<(24-e)
        a=h.same(round(v) for v in slope)
        assert -32768<a<0
        residual=[v+F(a*T*T,scale) for v in P2]
        target=[v+(125*M)*Q+k/2+33280-F(1,2) for v,k in zip(y,residual)]
        U0=[(a-r)*scale+32768 for r in slope]
        H=h.same(round((v-u)/Q) for v,u in zip(target,U0))
        U=h.same(round(v)-Q*H for v in target)
        B=(U-a*w)%(2*S)
        errors=[max(abs(v-(Q*H+U)) for v in target),
                T*max(abs(v-a+F(U-32768,scale)) for v in slope),
                max(map(abs,residual))/2,max(map(abs,P3))/4,
                top*(1<<40)*delta**4/24,F(T,1<<(9-e)),F(1,2)]
        radius=sum(errors)
        shift=8-e
        first=abs(U)+abs(a)*T
        product=((first+65535)>>16)*T
        last=first+((product+(1<<shift)-1)>>shift)
        status="width" if max(first,product,last)>=S else "error" if radius>=512 else "live"
        rows.append({"first":w-T,"e":e,"U":U,"A":a,"status":status,"abs":[first,product,last],
                     "errors":[int(v*10**6)+1 for v in errors],"bound_micro":int(radius*10**6)+1})
        table.append((a%(2*S),B,H) if status=="live" else (0,0,0))
    raw=b"".join(struct.pack("<III",*t) for t in table)
    inc=("static const struct row bank[256] = {\n"+"".join("  {%du,%du,%du},\n"%t for t in table)+"};\n").encode()
    return raw,inc,{"plan":sha("PLAN.md"),"driver":sha("synth.py"),"bin":digest(raw),"inc":digest(inc),
                    "tally":dict(Counter(x["status"] for x in rows)),"rows":rows,
                    "max_micro":max(r["bound_micro"] for r in rows if r["status"]=="live")}


if __name__=="__main__":
    b,c,d=make()
    (HERE/"bank.bin").write_bytes(b)
    (HERE/"bank.inc").write_bytes(c)
    save("design.json",d)
    print(d["tally"],d["max_micro"],list(map(max,zip(*(v["abs"] for v in d["rows"])))))
