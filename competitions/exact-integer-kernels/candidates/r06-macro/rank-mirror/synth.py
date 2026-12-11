"""One raw center rank, no coefficient or offset payload."""
from fractions import Fraction as F
from hashlib import sha256
from importlib import util
import json
from pathlib import Path
import struct

HERE=Path(__file__).resolve().parent
S,M,T,O,LO=1<<31,1<<23,1<<15,0x3e000000,0xbf800000
ARCH=("rv32im","thumbv6m")


def digest(b):
    return sha256(b).hexdigest()


def sha(n):
    return digest((HERE/n).read_bytes())


def save(n,d):
    (HERE/n).write_bytes((json.dumps(d,indent=2)+"\n").encode())


def load(n):
    p=HERE.parent/n
    assert sha(p)=={"embedded-step/synth.py":"edbd0751e272ee184327936a102cbfe761a97c7b509cd3ddbcdf7188aac8ec39",
                    "octave-step/synth.py":"de22da15244d6ec240dca96eaa9f7164286e0845ff03354a67bcfe81ab1735ca"}[n]
    s=util.spec_from_file_location("adjacent",p)
    h=util.module_from_spec(s)
    s.loader.exec_module(h)
    return h


def base():
    return load("embedded-step/synth.py").parent()


def make():
    e=load("embedded-step/synth.py")
    hull=load("octave-step/synth.py").polynomial
    tab=[]
    records=[]
    for i in range(128):
        x=F(257+2*i,256)
        l=e.exp(x+F(1,256))[0]
        h=e.exp(x-F(1,256))[1]
        E=e.exponent(l)
        rec={"row":i,"w":LO+i*65536,"E":E}
        records.append(rec)
        if E!=e.exponent(h):
            rec["kind"]="seam"
            tab.append(0)
            continue
        assert E in (-3,-2)
        y=[z*(1<<(31-E)) for z in e.exp(x)]
        off=256*((126+E)*M-O)
        R=e.same(round(v+off+144) for v in y)
        assert 0<R<2*S
        A=256+((R>>23)&255)
        W=2*(R%M)+32*A
        maxm=A*T
        umax=W+maxm
        prod=((umax+1023)>>10)*T
        radius=maxm+((prod+16383)>>14)
        assert max(prod,umax,maxm)<S
        # p=R-m-floor((floor(U/1024))*t/16384). Both floor errors centered.
        def error(v):
            return hull([v+off+144-R-F(1,2),
                        -v/256+A*T+F(W-512,512),
                        v/(2*256**2)-64*A,
                        -v/(6*256**3)])
        trunc=F(3,2)
        rem=h*(1<<(31-E))/(24*256**4)
        bound=max(map(error,y))+trunc+rem
        rec.update(A=A,W=W,interval=[R-radius,R+radius],product=prod,
                   bound_micro=int(bound*10**6)+1)
        if not 0<R-radius<R+radius<2*S:
            rec["kind"]="width"
        elif bound>=16:
            rec["kind"]="precision"
        else:
            rec["kind"]="live"
        tab.append(R if rec["kind"]=="live" else 0)
    data=struct.pack("<128I",*tab)
    source=("static const uint32_t table[128] = {\n"+"".join("  %du,\n"%v for v in tab)+"};\n").encode()
    return data,source,{"driver":sha("synth.py"),"plan":sha("PLAN.md"),"bin":digest(data),"inc":digest(source),
              "live":sum(bool(v) for v in tab),"max_micro":max(r.get("bound_micro",0) for r in records),"rows":records}


if __name__=="__main__":
    b,c,d=make()
    (HERE/"bank.bin").write_bytes(b)
    (HERE/"bank.inc").write_bytes(c)
    save("design.json",d)
    print(d["live"],d["max_micro"],[(r["row"],r["kind"]) for r in d["rows"] if r["kind"]!="live"][:10])
