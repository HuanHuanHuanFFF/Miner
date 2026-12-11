"""Construct the translating origin for raw A*w+B; bound all truncations."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from importlib import util
import json
from pathlib import Path
import struct

HERE=Path(__file__).resolve().parent
T=1<<15
M,Q,S=1<<23,1<<14,1<<31
LO=0xbf800000
MODES=("unit","both")
ARCH=("rv32im","thumbv6m")


def digest(raw):
    return sha256(raw).hexdigest()


def sha(n):
    return digest((HERE/n).read_bytes())


def save(n,d):
    (HERE/n).write_bytes((json.dumps(d,indent=2)+"\n").encode())


def prior():
    p=HERE.parent/"embedded-step/synth.py"
    assert sha(p)=="edbd0751e272ee184327936a102cbfe761a97c7b509cd3ddbcdf7188aac8ec39"
    s=util.spec_from_file_location("es",p)
    h=util.module_from_spec(s)
    s.loader.exec_module(h)
    return h


def parent():
    return prior().parent()


def tool(n):
    pins={"octave-step/check.py":"a0bbc8ce8e44d6d40f68d0d37a8d6b499228cbb6e0be2013c6417bc23d82b517",
          "embedded-step/price.py":"7af9068cdee3a3dead19c91c3935314455c71f1cc20e44a4e54aaaf09c585b77"}
    p=HERE.parent/n
    assert sha(p)==pins[n]
    s=util.spec_from_file_location("adapter",p)
    h=util.module_from_spec(s)
    if n=="octave-step/check.py":
        import sys
        src=p.with_name("synth.py")
        assert sha(src)=="de22da15244d6ec240dca96eaa9f7164286e0845ff03354a67bcfe81ab1735ca"
        old=sys.modules["synth"]
        spec=util.spec_from_file_location("synth",src)
        module=util.module_from_spec(spec)
        try:
            sys.modules["synth"]=module
            spec.loader.exec_module(module)
            s.loader.exec_module(h)
        finally:
            sys.modules["synth"]=old
    else:
        s.loader.exec_module(h)
    return h


def cell(i,es):
    e=int(i>=128)
    w=LO+(i<<16) if not e else LO+M+((i-128)<<15)
    mid=w+(T>>e)
    x=F(257+2*i,256)
    l=es.exp(x+F(1,256))[0]
    h=es.exp(x-F(1,256))[1]
    E=es.exponent(l)
    rec={"i":i,"start":w,"E":E}
    if E!=es.exponent(h):
        return (0,0,0),rec|{"kind":"seam"}
    y=[z*(1<<(37-E)) for z in es.exp(x)]
    b=[z/(2*256**2) for z in y]
    c=[-z/(6*256**3) for z in y]
    target=[(-v/256+3*cc/4)/T for v,cc in zip(y,c)]
    A=es.same(round(z*(1<<e)) for z in target)
    a=F(A,1<<e)
    assert -65536<A<0
    # The last shift is subtracted, so its mean direction is +1/2.
    origin=(126+E)*M
    curv=[z+64*a for z in b]
    full=[z+Q*origin+t/2+9216-F(1,2) for z,t in zip(y,curv)]
    ideal=[(a-z)*(1<<24)+32768 for z in target]
    H=es.same(round((x-u)/Q) for x,u in zip(full,ideal))
    U=es.same(round(x)-Q*H for x in full)
    B=(U-A*mid)%(2*S)
    mu=F(U-32768,1<<24)
    err=[max(abs(z-H*Q-U) for z in full),max(abs(z-a+mu) for z in target)*T,
         max(map(abs,curv))/2,max(map(abs,c))/4,
         h*(1<<(37-E))/(24*256**4),F(64),F(1,2)]
    limits=[abs(U)+abs(A)*(T>>e)]
    limits.append(((limits[0]+65535)>>16)*T)
    limits.append(limits[0]+((limits[1]+255)>>8))
    assert max(limits)<S and 0<H<S
    assert (mid*A+B)%(2*S)==U%(2*S)
    rec.update(kind="live" if sum(err)<1024 else "error",U=U,abs_bounds=limits,
               errors_micro=[int(v*10**6)+1 for v in err],bound_micro=int(sum(err)*10**6)+1)
    return ((A%(2*S),B,H) if rec["kind"]=="live" else (0,0,0)),rec


def build():
    es=prior()
    cells,rows=zip(*(cell(i,es) for i in range(384)))
    blob=b"".join(struct.pack("<III",*v) for v in cells)
    src=("static const struct entry bank[384] = {\n"+"".join("  {%du,%du,%du},\n"%v for v in cells)+"};\n").encode("ascii")
    return blob,src,{"generator":sha("synth.py"),"plan":sha("PLAN.md"),"bin":digest(blob),"inc":digest(src),
                     "tally":dict(Counter(r["kind"] for r in rows)),
                     "max_micro":max(r.get("bound_micro",0) for r in rows),"rows":list(rows)}


if __name__=="__main__":
    b,c,d=build()
    (HERE/"bank.bin").write_bytes(b)
    (HERE/"bank.inc").write_bytes(c)
    save("design.json",d)
    print(d["tally"],d["max_micro"])
